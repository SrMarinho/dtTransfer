"""
Performance benchmark: ConnectorX+ADBC vs cursor+COPY.

Usage:
    .venv/Scripts/python.exe scripts/benchmark.py
"""
import sys
import time
from dataclasses import dataclass
from typing import Optional

sys.path.insert(0, ".")

from src.engine.workspace.bootstrap import bootstrap
from src.factories.entity_registry import EntityRegistry
from src.core.reader import read_arrow, read_arrow_v1, arrow_batches, arrow_to_rows
from src.core.writer import write_arrow, _sanitize_arrow
from src.core.entity import filter_columns
from src.core import settings

ENTITIES = [
    "biMktNaz/modalidades_creditos",        # ~2 rows   (small)
    "biMktNaz/tipos_acordo_comercial",      # ~21 rows  (small)
    "biMktNaz/acordo_comercial_status",     # ~5 rows   (small)
    "biMktNaz/produto",                     # ~37k rows (large)
    "biMktNaz/nf_compra",                   # large
]

ROW_CAP = None  # None = sem limite (query completa)


@dataclass
class BenchResult:
    scenario: str
    entity: str
    rows: int
    read_ms: float
    write_ms: float
    total_ms: float
    rows_per_sec: float
    error: Optional[str] = None


def _get_entity(key: str):
    return EntityRegistry.getInstance(key, {})


def _truncate(entity):
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    cur.execute(f"TRUNCATE TABLE {entity.name}")
    conn.commit()
    cur.close()
    conn.close()


def _cx_limit(sql: str, n: int, driver: str) -> str:
    clean = sql.strip().rstrip(";")
    if driver == "sqlserver":
        return f"SELECT TOP {n} * FROM ({clean}) _lim"
    if driver in ("pgsql", "postgres"):
        return f"SELECT * FROM ({clean}) _lim LIMIT {n}"
    if driver == "oracle":
        return f"SELECT * FROM ({clean}) WHERE ROWNUM <= {n}"
    return clean


def _bench_cx_adbc(entity, query: str) -> BenchResult:
    """ConnectorX read + ADBC/fast_executemany write."""
    try:
        t0 = time.perf_counter()
        arrow_table = read_arrow(entity.fromDriver, query)
        read_ms = (time.perf_counter() - t0) * 1000

        if arrow_table is None:
            return BenchResult("cx_adbc", entity.name, 0, read_ms, 0, read_ms, 0,
                               "read_arrow returned None (driver not supported)")

        _truncate(entity)
        rows = 0
        write_ms = 0.0
        for chunk in arrow_batches(arrow_table, settings.BATCH_SIZE):
            tw = time.perf_counter()
            ok = write_arrow(entity.toDriver, entity.name, entity.columns, chunk)
            if not ok:
                entity.insert(list(arrow_to_rows(_sanitize_arrow(chunk))))
            write_ms += (time.perf_counter() - tw) * 1000
            rows += len(chunk)

        total_ms = read_ms + write_ms
        rps = rows / (total_ms / 1000) if total_ms > 0 else 0
        return BenchResult("cx_adbc", entity.name, rows, read_ms, write_ms, total_ms, rps)
    except Exception as e:
        return BenchResult("cx_adbc", entity.name, 0, 0, 0, 0, 0, str(e))


def _bench_cx_arrow_adbc(entity, query: str) -> BenchResult:
    """ConnectorX arrow (v1) read + ADBC/fast_executemany write."""
    try:
        t0 = time.perf_counter()
        arrow_table = read_arrow_v1(entity.fromDriver, query)
        read_ms = (time.perf_counter() - t0) * 1000

        if arrow_table is None:
            return BenchResult("cx_arrow_adbc", entity.name, 0, read_ms, 0, read_ms, 0,
                               "read_arrow_v1 returned None")

        _truncate(entity)
        rows = 0
        write_ms = 0.0
        for chunk in arrow_batches(arrow_table, settings.BATCH_SIZE):
            tw = time.perf_counter()
            ok = write_arrow(entity.toDriver, entity.name, entity.columns, chunk)
            if not ok:
                entity.insert(list(arrow_to_rows(_sanitize_arrow(chunk))))
            write_ms += (time.perf_counter() - tw) * 1000
            rows += len(chunk)

        total_ms = read_ms + write_ms
        rps = rows / (total_ms / 1000) if total_ms > 0 else 0
        return BenchResult("cx_arrow_adbc", entity.name, rows, read_ms, write_ms, total_ms, rps)
    except Exception as e:
        return BenchResult("cx_arrow_adbc", entity.name, 0, 0, 0, 0, 0, str(e))


def _bench_cx_copy(entity, query: str) -> BenchResult:
    """ConnectorX read + psycopg2 COPY (entity.insert, skip write_arrow)."""
    try:
        t0 = time.perf_counter()
        arrow_table = read_arrow(entity.fromDriver, query)
        read_ms = (time.perf_counter() - t0) * 1000

        if arrow_table is None:
            return BenchResult("cx_copy", entity.name, 0, read_ms, 0, read_ms, 0,
                               "read_arrow returned None (driver not supported)")

        _truncate(entity)
        rows = 0
        write_ms = 0.0
        for chunk in arrow_batches(arrow_table, settings.BATCH_SIZE):
            tw = time.perf_counter()
            entity.insert(list(arrow_to_rows(_sanitize_arrow(chunk))))
            write_ms += (time.perf_counter() - tw) * 1000
            rows += len(chunk)

        total_ms = read_ms + write_ms
        rps = rows / (total_ms / 1000) if total_ms > 0 else 0
        return BenchResult("cx_copy", entity.name, rows, read_ms, write_ms, total_ms, rps)
    except Exception as e:
        return BenchResult("cx_copy", entity.name, 0, 0, 0, 0, 0, str(e))


def _bench_cursor_copy(entity) -> BenchResult:
    """cursor.fetchmany read + psycopg2 COPY (legacy path)."""
    try:
        query = str(entity.getQuery())

        conn = entity.fromDriver.connection()
        cur = conn.cursor()

        t0 = time.perf_counter()
        cur.execute(query)
        rows_total = 0
        all_rows = []
        while True:
            batch = cur.fetchmany(settings.BATCH_SIZE)
            if not batch:
                break
            batch = filter_columns(entity.columns, batch, cur.description)
            all_rows.append(batch)
            rows_total += len(batch)
        read_ms = (time.perf_counter() - t0) * 1000
        cur.close()
        conn.close()

        _truncate(entity)
        write_ms = 0.0
        for batch in all_rows:
            tw = time.perf_counter()
            entity.insert(batch)
            write_ms += (time.perf_counter() - tw) * 1000

        total_ms = read_ms + write_ms
        rps = rows_total / (total_ms / 1000) if total_ms > 0 else 0
        return BenchResult("cursor_copy", entity.name, rows_total, read_ms, write_ms, total_ms, rps)
    except Exception as e:
        return BenchResult("cursor_copy", entity.name, 0, 0, 0, 0, 0, str(e))


def _print_table(results: list[BenchResult]):
    col = "{:<28} {:<13} {:>6} {:>9} {:>9} {:>9} {:>10}"
    sep = "-" * 90
    header = col.format("entity", "scenario", "rows", "read_ms", "write_ms", "total_ms", "rows/sec")
    print(f"\n{'=' * 90}")
    print("  BENCHMARK RESULTS")
    print(f"{'=' * 90}")
    print(header)
    print(sep)
    prev_entity = None
    for r in sorted(results, key=lambda x: (x.entity, x.scenario)):
        if prev_entity and prev_entity != r.entity:
            print()
        prev_entity = r.entity
        err = f"  [!] {r.error}" if r.error else ""
        print(col.format(
            r.entity[:28], r.scenario, r.rows,
            f"{r.read_ms:.0f}", f"{r.write_ms:.0f}", f"{r.total_ms:.0f}",
            f"{r.rows_per_sec:.0f}",
        ) + err)
    print(f"{'=' * 90}\n")


def main():
    print("Bootstrapping workspace...")
    bootstrap()

    results = []
    for key in ENTITIES:
        print(f"\n[{key}]")
        entity = _get_entity(key)
        raw_query = str(entity.getQuery())
        query = _cx_limit(raw_query, ROW_CAP, entity.fromDriver.driver) if ROW_CAP else raw_query

        print(f"  cx_adbc        ...", end=" ", flush=True)
        r = _bench_cx_adbc(entity, query)
        results.append(r)
        print(f"{r.rows} rows, {r.total_ms:.0f}ms" + (f"  [!] {r.error}" if r.error else ""))

        print(f"  cx_arrow_adbc  ...", end=" ", flush=True)
        r = _bench_cx_arrow_adbc(entity, query)
        results.append(r)
        print(f"{r.rows} rows, {r.total_ms:.0f}ms" + (f"  [!] {r.error}" if r.error else ""))

        print(f"  cx_copy        ...", end=" ", flush=True)
        r = _bench_cx_copy(entity, query)
        results.append(r)
        print(f"{r.rows} rows, {r.total_ms:.0f}ms" + (f"  [!] {r.error}" if r.error else ""))

        print(f"  cursor_copy    ...", end=" ", flush=True)
        r = _bench_cursor_copy(entity)
        results.append(r)
        print(f"{r.rows} rows, {r.total_ms:.0f}ms" + (f"  [!] {r.error}" if r.error else ""))

    _print_table(results)


if __name__ == "__main__":
    main()
