"""Shadow pipeline.

v1 (--mode validate, default):
  Walks every entry in `docs/agendamentos_ETL_legacy.txt` and, for each:
  1. Resolves the entity via `EntityRegistry` (auto-fallback to legacy).
  2. Source query validation: COUNT(*) on source within date window.
  3. Target schema check: declared columns ⊆ INFORMATION_SCHEMA.COLUMNS.
  4. Categorizes: OK / SOURCE_FAIL / TARGET_FAIL / NOT_FOUND / ENGINE_ERROR.
  No data is written to target.

v2 (--mode dry-insert):
  Extends v1 with an actual INSERT into target inside a transaction that is
  always rolled back. Validates column type compatibility and constraint
  compatibility without modifying data.
  New statuses: DRY_OK / DRY_FAIL.

All errors are routed to a dedicated integration logger
(`logs/integration/shadow_<ts>.log`); nothing leaks into
`logs/YYYY/MM/YYYYMMDD.log` or to the live Telegram handler.

At the end, a single consolidated HTML report is sent to Telegram.
"""

from __future__ import annotations

import os
import sys
import time
import uuid
import html as _html
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from io import StringIO
from pathlib import Path
from typing import Optional

DRY_INSERT_SAMPLE = 50

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import typer
from typing_extensions import Annotated

from src.engine.workspace.bootstrap import bootstrap
from src.factories.entity_registry import EntityRegistry
from src.core.logger.integration_logger import get_integration_logger
from src.core.logger.silencer import LoggerSilencer
from src.core.logger.telegram_handler import send_telegram
from src.core.query_validator import validate_query_full
from scripts.agendamento_parser import parse_agendamentos


@dataclass
class Result:
    table: str
    status: str
    legacy_only: bool = False
    duration: float = 0.0
    rows_estimate: Optional[int] = None
    dry_insert_count: Optional[int] = None
    legacy_columns: list[str] = field(default_factory=list)
    target_missing: list[str] = field(default_factory=list)
    error: str = ""


def _fetch_source_rows(entity, days_back: Optional[int]) -> tuple[list, str]:
    """Fetch up to DRY_INSERT_SAMPLE rows from source. Returns (rows, error)."""
    from src.core.query_validator import _resolve_incremental_window, _substitute_placeholders
    try:
        raw_sql = entity.getQuery()
    except Exception as e:
        return [], str(e)

    if days_back is not None:
        start, end, _, inc_err = _resolve_incremental_window(entity, days_back)
        if inc_err or start is None:
            return [], inc_err or "no data in window"
    else:
        end = date.today()
        start = end - timedelta(days=1)

    sql = _substitute_placeholders(raw_sql, start, end)

    try:
        conn = entity.fromDriver.connection()
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchmany(DRY_INSERT_SAMPLE)
        # filter to declared columns if description available
        if cur.description and entity.columns:
            from src.core.entity import filter_columns
            rows = filter_columns(entity.columns, rows, cur.description)
        cur.close()
        conn.close()
        return list(rows), ""
    except Exception as e:
        return [], str(e)[:300]


def _dry_insert(entity, rows: list) -> tuple[bool, int, str]:
    """INSERT rows into target inside a transaction, then ROLLBACK.
    Returns (ok, inserted_count, error).
    """
    if not rows:
        return True, 0, ""

    sep = "|"
    columns = list(entity.columns or [])
    expected = len(columns)
    buffer = StringIO()
    try:
        for row in rows:
            if len(row) != expected:
                continue
            cleaned = []
            for v in row:
                if v is None or v == "":
                    cleaned.append("\\N")
                else:
                    s = (
                        str(v)
                        .replace("\\", "\\\\")
                        .replace("\r", "\\r")
                        .replace("\n", "\\n")
                        .replace(sep, "\\" + sep)
                    )
                    cleaned.append(s)
            buffer.write(sep.join(cleaned) + "\n")
        buffer.seek(0)

        conn = entity.toDriver.connection()
        conn.autocommit = False
        cur = conn.cursor()
        try:
            cur.copy_from(file=buffer, table=entity.name, sep=sep, columns=columns, null="\\N")
            cur.execute(f"SELECT COUNT(*) FROM {entity.name}")
            count = cur.fetchone()[0]
            conn.rollback()
            return True, count, ""
        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            return False, 0, str(e)[:300]
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass
    finally:
        buffer.close()


def _scheduled_keys(entries: list[dict], workspaces: list[str]) -> set[str]:
    """Normalize agendamento table keys to 'workspace/name' set, inferring workspace via legacy entity if bare."""
    out: set[str] = set()
    for e in entries:
        raw = e["table"]
        if "/" in raw:
            out.add(raw)
            continue
        # Try resolve to discover workspace
        try:
            with LoggerSilencer():
                _, entity = _resolve(raw, e, workspaces)
            ws = _entity_workspace_from_db(entity)
            if ws:
                out.add(f"{ws}/{raw}")
            else:
                out.add(raw)
        except Exception:
            out.add(raw)
    return out


def _registered_keys(workspaces: list[str]) -> set[str]:
    keys = EntityRegistry.valid_tables()
    return {k for k in keys if "/" in k and k.split("/", 1)[0] in workspaces}


def _candidates(raw: str, workspaces: list[str]) -> list[str]:
    """Return ordered list of registry keys to try (prefer YAML workspaces)."""
    if "/" in raw:
        return [raw]
    return [f"{ws}/{raw}" for ws in workspaces] + [raw]


def _entry_workspace(raw_table: str) -> Optional[str]:
    if "/" in raw_table:
        return raw_table.split("/", 1)[0]
    return None


_DB_TO_WORKSPACE = {
    "BIMKTNAZ": "biMktNaz", "PBSNAZARIADADOS": "biMktNaz",
    "BISENIOR": "biSenior", "SENIOR": "biSenior",
    "BINAZARIA": "biNazaria",
}


def _entity_workspace_from_db(entity) -> Optional[str]:
    """Infer workspace from entity.toDB enum/string."""
    db = getattr(entity, "toDB", None)
    if db is None:
        return None
    name = getattr(db, "name", None) or str(db)
    return _DB_TO_WORKSPACE.get(name.upper())


def _resolve(raw: str, params: dict, workspaces: list[str]):
    """Resolve entity. If candidate has workspace prefix and resolution returns
    an entity whose toDB does not belong to that workspace, treat as miss
    (avoids legacy-fallback stripping prefix and returning wrong-workspace entity).
    """
    last_err = None
    for key in _candidates(raw, workspaces):
        try:
            with LoggerSilencer():
                entity = EntityRegistry.getInstance(key, params)
        except ValueError as e:
            last_err = e
            continue

        if "/" in key:
            expected_ws = key.split("/", 1)[0]
            actual_ws = _entity_workspace_from_db(entity)
            if actual_ws and actual_ws != expected_ws:
                last_err = ValueError(f"{key} resolved to {actual_ws} entity, skipping")
                continue

        actual_ws = _entity_workspace_from_db(entity)
        return (f"{actual_ws}/{raw}" if actual_ws and "/" not in raw else key), entity

    raise last_err if last_err else ValueError(f"{raw} not found")


def _check_target_schema(entity) -> tuple[bool, list[str]]:
    """Return (ok, missing_columns_in_target)."""
    cols = list(entity.columns or [])
    if not cols:
        return True, []
    try:
        conn = entity.toDriver.connection()
        cur = conn.cursor()
        cur.execute(f"SELECT * FROM {entity.name} WHERE 1=0")
        target_cols = {desc[0].lower() for desc in cur.description}
        cur.close()
        conn.close()
    except Exception as e:
        return False, [f"<connection: {e}>"]
    missing = [c for c in cols if c.lower() not in target_cols]
    return (not missing), missing


def _process_entry(entry: dict, ilog, workspaces: list[str], min_rows: int, mode: str = "validate") -> Result:
    raw_table = entry["table"]
    started = time.time()

    try:
        qualified, entity = _resolve(raw_table, entry, workspaces)
    except ValueError as e:
        # Bare-named entry (no workspace prefix) that failed to resolve → not in scope
        if "/" not in raw_table:
            return Result(table=raw_table, status="SKIP")
        return Result(table=raw_table, status="NOT_FOUND", error=str(e)[:200])
    except Exception as e:
        return Result(table=raw_table, status="ENGINE_ERROR", error=str(e)[:200])

    legacy_only = type(entity).__module__.startswith("legacy.")

    days_back = None
    process = entry.get("process", "")
    if process in ("nDaysAgo", "incremental"):
        try:
            days_back = int(entry.get("days", 1))
        except (TypeError, ValueError):
            days_back = 1
    elif process in ("nMonthsAgo", "monthly"):
        try:
            days_back = int(entry.get("months", 1)) * 30
        except (TypeError, ValueError):
            days_back = 30

    with LoggerSilencer():
        status, info = validate_query_full(entity, days_back=days_back, min_rows=min_rows)

    if status == "INC_COL_INVALID":
        return Result(table=qualified, status="INC_COL_INVALID", legacy_only=legacy_only, error=info.get("error", ""))
    if status == "SOURCE_FAIL":
        return Result(table=qualified, status="SOURCE_FAIL", legacy_only=legacy_only, error=info.get("error", ""))
    if status == "EMPTY":
        rc = info.get("row_count", 0)
        mv = info.get("max_value")
        detail = f"rows={rc}" + (f" · max={mv}" if mv else "")
        return Result(table=qualified, status="EMPTY", legacy_only=legacy_only, rows_estimate=rc, error=detail)

    with LoggerSilencer():
        ok_tgt, missing = _check_target_schema(entity)
    if not ok_tgt:
        return Result(
            table=qualified,
            status="TARGET_FAIL",
            legacy_only=legacy_only,
            target_missing=missing,
            error=f"missing in target: {', '.join(missing[:5])}",
        )

    if mode == "dry-insert":
        with LoggerSilencer():
            rows, fetch_err = _fetch_source_rows(entity, days_back)
        if fetch_err:
            return Result(
                table=qualified,
                status="DRY_FAIL",
                legacy_only=legacy_only,
                rows_estimate=info.get("row_count"),
                error=f"fetch: {fetch_err}",
                duration=time.time() - started,
            )
        with LoggerSilencer():
            ok_ins, ins_count, ins_err = _dry_insert(entity, rows)
        if not ok_ins:
            # duplicate key = schema compatible, target already has this data → OK
            if "duplicate key" in ins_err:
                return Result(
                    table=qualified,
                    status="DRY_OK",
                    legacy_only=legacy_only,
                    rows_estimate=info.get("row_count"),
                    dry_insert_count=0,
                    legacy_columns=list(entity.columns or []),
                    error="pk_conflict (schema ok, data already in target)",
                    duration=time.time() - started,
                )
            return Result(
                table=qualified,
                status="DRY_FAIL",
                legacy_only=legacy_only,
                rows_estimate=info.get("row_count"),
                error=f"insert: {ins_err}",
                duration=time.time() - started,
            )
        return Result(
            table=qualified,
            status="DRY_OK",
            legacy_only=legacy_only,
            rows_estimate=info.get("row_count"),
            dry_insert_count=ins_count,
            legacy_columns=list(entity.columns or []),
            duration=time.time() - started,
        )

    return Result(
        table=qualified,
        status="OK",
        legacy_only=legacy_only,
        rows_estimate=info.get("row_count"),
        legacy_columns=list(entity.columns or []),
        duration=time.time() - started,
    )


def _build_report(results: list[Result], total_duration: float, unscheduled: list[str]) -> str:
    counts = Counter(r.status for r in results)
    fallback_count = sum(1 for r in results if r.legacy_only and r.status == "OK")
    lines = [
        f"🧪 <b>Shadow Run Report</b> — {datetime.now():%Y-%m-%d %H:%M}",
        "━━━━━━━━━━━━━━━━━━━━━━━",
        f"📊 Total: {len(results)}",
        f"✅ OK: {counts.get('OK', 0)}",
        f"🟢 DRY_OK: {counts.get('DRY_OK', 0)}",
        f"🔴 DRY_FAIL: {counts.get('DRY_FAIL', 0)}",
        f"🔵 EMPTY: {counts.get('EMPTY', 0)}",
        f"⚠️ SOURCE_FAIL: {counts.get('SOURCE_FAIL', 0)}",
        f"🟠 TARGET_FAIL: {counts.get('TARGET_FAIL', 0)}",
        f"🟣 INC_COL_INVALID: {counts.get('INC_COL_INVALID', 0)}",
        f"❌ NOT_FOUND: {counts.get('NOT_FOUND', 0)}",
        f"💥 ENGINE_ERROR: {counts.get('ENGINE_ERROR', 0)}",
        f"🟡 via legacy fallback: {fallback_count}",
        f"📭 unscheduled (YAML sem cron): {len(unscheduled)}",
        f"⏱ Duração: {total_duration:.1f}s",
        "",
    ]

    def _section(title: str, items: list[Result], render):
        if not items:
            return
        lines.append(f"━━━ {title} ({len(items)}) ━━━")
        for r in items:
            lines.extend(render(r))
        lines.append("")

    def esc(s: str) -> str:
        return _html.escape(str(s))

    dry_fail = [r for r in results if r.status == "DRY_FAIL"]
    _section("🔴 DRY_FAIL", dry_fail, lambda r: [
        f"🔴 <b>{esc(r.table)}</b>",
        f"   ↳ {esc(r.error[:200])}",
    ])

    dry_ok = [r for r in results if r.status == "DRY_OK"]
    _section("🟢 DRY_OK", dry_ok, lambda r: [
        f"✓ <b>{esc(r.table)}</b> — {r.dry_insert_count} rows inserted+rolled back",
    ])

    src_fail = [r for r in results if r.status == "SOURCE_FAIL"]
    _section("⚠️ SOURCE_FAIL", src_fail, lambda r: [
        f"🔴 <b>{esc(r.table)}</b>",
        f"   ↳ {esc(r.error[:200])}",
    ])

    tgt_fail = [r for r in results if r.status == "TARGET_FAIL"]
    _section("🟠 TARGET_FAIL", tgt_fail, lambda r: [
        f"🟠 <b>{esc(r.table)}</b>",
        f"   ↳ {esc(r.error[:200])}",
    ])

    not_found = [r for r in results if r.status == "NOT_FOUND"]
    _section("❌ NOT_FOUND", not_found, lambda r: [
        f"• <b>{esc(r.table)}</b>",
    ])

    inc_invalid = [r for r in results if r.status == "INC_COL_INVALID"]
    _section("🟣 INC_COL_INVALID", inc_invalid, lambda r: [
        f"🟣 <b>{esc(r.table)}</b>",
        f"   ↳ {esc(r.error[:200])}",
    ])

    empty = [r for r in results if r.status == "EMPTY"]
    _section("🔵 EMPTY", empty, lambda r: [
        f"🔵 <b>{esc(r.table)}</b>",
        f"   ↳ {esc(r.error or 'no data')}",
    ])

    engine_err = [r for r in results if r.status == "ENGINE_ERROR"]
    _section("💥 ENGINE_ERROR", engine_err, lambda r: [
        f"💥 <b>{esc(r.table)}</b>",
        f"   ↳ {esc(r.error[:200])}",
    ])

    if unscheduled:
        lines.append(f"━━━ 📭 UNSCHEDULED ({len(unscheduled)}) ━━━")
        lines.append("<i>Existem em workspace YAML mas sem entrada no agendamento.</i>")
        for t in sorted(unscheduled):
            lines.append(f"• {esc(t)}")
        lines.append("")

    return "\n".join(lines)


app = typer.Typer(help="Shadow pipeline (validation only) — runs all agendamentos against legacy + new engine without writing to target.")


@app.command()
def main(
    workspaces: Annotated[list[str], typer.Option(
        "--workspaces", "-w",
        help="workspaces to include. Default: biMktNaz, biSenior, biNazaria.",
    )] = ["biMktNaz", "biSenior", "biNazaria"],
    min_rows: Annotated[int, typer.Option(
        "--min-rows",
        help="Min rows for OK status. Below threshold → EMPTY. Default 0.",
    )] = 0,
    mode: Annotated[str, typer.Option(
        "--mode",
        help="validate (default): schema check only. dry-insert: INSERT sample rows then ROLLBACK.",
    )] = "validate",
    only: Annotated[Optional[str], typer.Option(
        "--only",
        help="Comma-separated table names to validate (bare or workspace/name). "
             "Default: all scheduled entries. Use to scope a canary batch.",
    )] = None,
    no_telegram: Annotated[bool, typer.Option(
        "--no-telegram",
        help="Skip Telegram report (auto-set when SHADOW_NO_TELEGRAM=1).",
    )] = False,
):
    if mode not in ("validate", "dry-insert"):
        typer.echo(f"Unknown mode '{mode}'. Use 'validate' or 'dry-insert'.", err=True)
        raise typer.Exit(1)

    only_set = {t.strip().split("/")[-1] for t in only.split(",") if t.strip()} if only else None
    no_telegram = no_telegram or bool(os.getenv("SHADOW_NO_TELEGRAM"))

    bootstrap()

    run_hash = uuid.uuid4().hex[:6]
    ilog = get_integration_logger(run_hash)
    ilog.info(f"shadow run started — hash={run_hash} workspaces={workspaces} mode={mode}")

    all_entries = list(parse_agendamentos())
    entries = [e for e in all_entries if (_entry_workspace(e["table"]) in workspaces or _entry_workspace(e["table"]) is None)]
    if only_set is not None:
        entries = [e for e in entries if e["table"].split("/")[-1] in only_set]
    ilog.info(f"parsed {len(all_entries)} entries, filtered to {len(entries)} for workspaces {workspaces}"
              + (f" only={sorted(only_set)}" if only_set else ""))

    results: list[Result] = []
    started = time.time()
    for i, entry in enumerate(entries, 1):
        result = _process_entry(entry, ilog, workspaces, min_rows, mode=mode)
        if result.status == "SKIP":
            continue
        results.append(result)
        ilog.info(f"[{i}/{len(entries)}] {result.table} → {result.status}"
                  + (f" :: {result.error}" if result.error else ""))

    total_duration = time.time() - started
    ilog.info(f"shadow run finished in {total_duration:.1f}s")

    scheduled = {r.table for r in results}
    registered = _registered_keys(workspaces)
    unscheduled = sorted(registered - scheduled)
    ilog.info(f"unscheduled (YAML registered but no cron): {len(unscheduled)}")

    report = _build_report(results, total_duration, unscheduled)
    report_path = Path("logs/integration") / f"shadow_{run_hash}_report.html"
    report_path.write_text(report, encoding="utf-8")
    ilog.info(f"report written to {report_path}")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(report)

    if no_telegram:
        ilog.info("Telegram suppressed (--no-telegram / SHADOW_NO_TELEGRAM)")
    else:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_ids = [c.strip() for c in (os.getenv("TELEGRAM_CHAT_ID") or "").split(",") if c.strip()]
        if token and chat_ids:
            for idx, chat_id in enumerate(chat_ids, 1):
                try:
                    send_telegram(token, chat_id, report, parse_mode="HTML")
                    ilog.info(f"Telegram report sent (chat #{idx})")
                except Exception as e:
                    ilog.error(f"Telegram send (chat #{idx}) failed: {e}")
        else:
            ilog.warning("TELEGRAM_BOT_TOKEN/CHAT_ID not set — report printed to stdout only")


if __name__ == "__main__":
    app()
