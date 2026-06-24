"""Integration tests for biMktNaz/nf_compra after adding report columns.

Validates, against the live local databases:
  - the new columns are projected by the source SQL
  - the target table physically has the new columns (DDL applied)
  - input row count == output row count (entrada bate com saida)
  - reloading multiple times yields the same result (idempotent, no duplicate inflation)

Bounded to a small sample and isolated in a scratch table, so it never
touches the real nf_compra data.
"""

import hashlib

import pytest

from tests.conftest import get_entity
from src.core.entity import filter_columns

pytestmark = pytest.mark.integration

ENTITY_KEY = "biMktNaz/nf_compra"
SCRATCH = "_it_nf_compra"
SAMPLE = 200
NEW_COLS = ["movimento", "data_hora", "formulario_origem", "tab_master_origem", "processar"]


def _source_sample(entity, n):
    """Fetch up to n projected rows from the source query + the column names."""
    conn = entity.fromDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(entity.getQuery())
        raw = cur.fetchmany(n)
        desc_cols = [d[0].lower() for d in cur.description]
        rows = filter_columns(entity.columns, raw, cur.description)
    finally:
        cur.close()
        conn.close()
    return rows, desc_cols


def _create_scratch(entity):
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(f"DROP TABLE IF EXISTS {SCRATCH}")
        cur.execute(f"CREATE TABLE {SCRATCH} (LIKE {entity.name} INCLUDING DEFAULTS)")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def _truncate_scratch(entity):
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(f"TRUNCATE TABLE {SCRATCH}")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def _load_scratch(entity, rows):
    driver = entity.toDriver.getDriver()
    conn = entity.toDriver.connection()
    try:
        driver.bulk_insert(conn, SCRATCH, entity.columns, rows)
    finally:
        conn.close()


def _scratch_count(entity):
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT COUNT(*) FROM {SCRATCH}")
        return cur.fetchone()[0]
    finally:
        cur.close()
        conn.close()


def _scratch_checksum(entity):
    """Order-independent checksum of the whole scratch table."""
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    try:
        cols = ", ".join(entity.columns)
        cur.execute(f"SELECT {cols} FROM {SCRATCH} ORDER BY {cols}")
        h = hashlib.sha256()
        for r in cur.fetchall():
            h.update(repr(r).encode("utf-8"))
        return h.hexdigest()
    finally:
        cur.close()
        conn.close()


@pytest.fixture(scope="module")
def entity():
    return get_entity(ENTITY_KEY)


@pytest.fixture(scope="module")
def sample(entity):
    rows, desc_cols = _source_sample(entity, SAMPLE)
    if not rows:
        pytest.skip("nf_compra: source returned no rows")
    return rows, desc_cols


@pytest.fixture(scope="module")
def scratch(entity, sample):
    _create_scratch(entity)
    yield
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(f"DROP TABLE IF EXISTS {SCRATCH}")
        conn.commit()
    finally:
        cur.close()
        conn.close()


def test_yaml_columns_match_source_projection(entity, sample):
    """Every YAML column (incl. the new ones) is produced by the source SQL."""
    _, desc_cols = sample
    missing = [c for c in entity.columns if c.lower() not in desc_cols]
    assert not missing, f"YAML columns not projected by SQL: {missing}"


def test_new_columns_projected_by_source(sample):
    _, desc_cols = sample
    missing = [c for c in NEW_COLS if c not in desc_cols]
    assert not missing, f"new columns missing from source query: {missing}"


def test_target_table_has_new_columns(entity):
    conn = entity.toDriver.connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_name = %s",
            (entity.name,),
        )
        cols = {r[0].lower() for r in cur.fetchall()}
    finally:
        cur.close()
        conn.close()
    missing = [c for c in NEW_COLS if c not in cols]
    assert not missing, f"new columns missing in target {entity.name}: {missing}"


def test_input_matches_output(entity, sample, scratch):
    rows, _ = sample
    _truncate_scratch(entity)
    _load_scratch(entity, rows)
    assert _scratch_count(entity) == len(rows)


def test_idempotent_reload_no_duplicate_inflation(entity, sample, scratch):
    """Reloading (truncate + insert) N times yields the same count and content."""
    rows, _ = sample
    counts, checksums = [], []
    for _ in range(3):
        _truncate_scratch(entity)
        _load_scratch(entity, rows)
        counts.append(_scratch_count(entity))
        checksums.append(_scratch_checksum(entity))
    assert counts == [len(rows)] * 3, f"row count drifted across reloads: {counts}"
    assert len(set(checksums)) == 1, "content differs across identical reloads"
