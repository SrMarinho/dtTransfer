"""Integration + idempotency tests for the new compras-report entities.

For each entity, against the live local databases:
  - target table exists with DB-managed created_at/updated_at
  - input row count == output row count (entrada bate com saida)
  - created_at/updated_at auto-populate on insert
  - reloading multiple times yields the same data (idempotent, no inflation)

Bounded to a small sample, isolated in per-entity scratch tables.
"""

import hashlib

import pytest

from tests.conftest import get_entity
from src.core.entity import filter_columns

pytestmark = pytest.mark.integration

SAMPLE = 100
NEW_ENTITIES = [
    "entidades",
    "nf_compra_totais",
    "nf_compra_parcelas",
    "pedidos_compras_parcelas",
    "compradores",
    "operacoes_fiscais",
    "tipos_operacoes",
    "nf_compra_divergencias_entrada",
]


def _scratch_name(entity):
    return f"_it_{entity.name}"


def _source_sample(entity, n):
    conn = entity.fromDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(entity.getQuery())
        raw = cur.fetchmany(n)
        rows = filter_columns(entity.columns, raw, cur.description)
    finally:
        cur.close()
        conn.close()
    return rows


def _pg(entity):
    return entity.toDriver.connection()


def _create_scratch(entity):
    scratch = _scratch_name(entity)
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cur.execute(f"DROP TABLE IF EXISTS {scratch}")
        cur.execute(f"CREATE TABLE {scratch} (LIKE {entity.name} INCLUDING DEFAULTS)")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def _drop_scratch(entity):
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cur.execute(f"DROP TABLE IF EXISTS {_scratch_name(entity)}")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def _truncate(entity):
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cur.execute(f"TRUNCATE TABLE {_scratch_name(entity)}")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def _load(entity, rows):
    driver = entity.toDriver.getDriver()
    conn = _pg(entity)
    try:
        driver.bulk_insert(conn, _scratch_name(entity), entity.columns, rows)
    finally:
        conn.close()


def _count(entity):
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT COUNT(*) FROM {_scratch_name(entity)}")
        return cur.fetchone()[0]
    finally:
        cur.close()
        conn.close()


def _checksum(entity):
    """Order-independent checksum over the replicated columns (excludes timestamps)."""
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cols = ", ".join(entity.columns)
        cur.execute(f"SELECT {cols} FROM {_scratch_name(entity)} ORDER BY {cols}")
        h = hashlib.sha256()
        for r in cur.fetchall():
            h.update(repr(r).encode("utf-8"))
        return h.hexdigest()
    finally:
        cur.close()
        conn.close()


@pytest.fixture(params=NEW_ENTITIES)
def fixture(request):
    entity = get_entity(f"biMktNaz/{request.param}")
    rows = _source_sample(entity, SAMPLE)
    if not rows:
        pytest.skip(f"{entity.name}: source returned no rows")
    _create_scratch(entity)
    yield entity, rows
    _drop_scratch(entity)


def test_target_table_has_auto_timestamps(fixture):
    entity, _ = fixture
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT column_name, column_default FROM information_schema.columns "
            "WHERE table_name = %s AND column_name IN ('created_at','updated_at')",
            (entity.name,),
        )
        defaults = {r[0]: r[1] for r in cur.fetchall()}
    finally:
        cur.close()
        conn.close()
    assert set(defaults) == {"created_at", "updated_at"}, f"{entity.name}: missing ts cols"
    for col, dflt in defaults.items():
        d = (dflt or "").lower()
        assert "now()" in d or "current_timestamp" in d, (
            f"{entity.name}.{col} no time default: {dflt}"
        )


def test_input_matches_output(fixture):
    entity, rows = fixture
    _truncate(entity)
    _load(entity, rows)
    assert _count(entity) == len(rows)


def test_timestamps_autopopulate(fixture):
    entity, rows = fixture
    _truncate(entity)
    _load(entity, rows)
    conn = _pg(entity)
    cur = conn.cursor()
    try:
        cur.execute(
            f"SELECT COUNT(*) FROM {_scratch_name(entity)} "
            f"WHERE created_at IS NULL OR updated_at IS NULL"
        )
        nulls = cur.fetchone()[0]
    finally:
        cur.close()
        conn.close()
    assert nulls == 0, f"{entity.name}: {nulls} rows with null created_at/updated_at"


def test_idempotent_reload(fixture):
    entity, rows = fixture
    counts, checksums = [], []
    for _ in range(3):
        _truncate(entity)
        _load(entity, rows)
        counts.append(_count(entity))
        checksums.append(_checksum(entity))
    assert counts == [len(rows)] * 3, f"{entity.name}: count drift {counts}"
    assert len(set(checksums)) == 1, f"{entity.name}: content differs across reloads"
