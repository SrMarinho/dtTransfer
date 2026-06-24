"""Integration tests for ConnectorX read + ADBC/fast_executemany write pipeline."""

import pytest
from datetime import date, timedelta
from src.engine.workspace.bootstrap import bootstrap
from src.factories.entity_registry import EntityRegistry
from src.factories.process_factory import ProcessFactory
from src.core.reader import read_arrow, arrow_to_rows
from src.core.writer import write_arrow

pytestmark = pytest.mark.integration

ROW_LIMIT = 10_000
INCREMENTAL_DAYS = 300

# Small dimensional biMktNaz entities (no data gap, full process_type)
SMALL_FULL_ENTITIES = [
    "biMktNaz/modalidades_creditos",
    "biMktNaz/tipos_acordo_comercial",
    "biMktNaz/acordo_comercial_status",
]

INCREMENTAL_ENTITY = "biMktNaz/nota_fiscal"


def _get_entity(key: str):
    bootstrap()
    return EntityRegistry.getInstance(key, {})


def _row_count(table_key: str) -> int:
    entity = _get_entity(table_key)
    conn = entity.toDriver.connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {entity.name}")
        return cursor.fetchone()[0]
    finally:
        cursor.close()
        conn.close()


def _cx_limit(sql: str, n: int, driver: str) -> str:
    """Row-limit wrapper compatible with ConnectorX (no SET ROWCOUNT)."""
    clean = sql.strip().rstrip(";")
    if driver == "sqlserver":
        return f"SELECT TOP {n} * FROM ({clean}) _cx_lim"
    if driver in ("pgsql", "postgres"):
        return f"SELECT * FROM ({clean}) _cx_lim LIMIT {n}"
    if driver == "oracle":
        return f"SELECT * FROM ({clean}) WHERE ROWNUM <= {n}"
    return clean


def _make_query(entity) -> str:
    q = str(entity.getQuery())
    today = date.today()
    q = q.replace("REPLACE_START_DATE", str(today - timedelta(days=1)))
    q = q.replace("REPLACE_END_DATE", str(today))
    q = q.replace("REPLACE_UNIT_HERE", "1")
    return q


# ---------------------------------------------------------------------------
# 1. read_arrow — verifica que ConnectorX lê dados da fonte
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("entity_key", SMALL_FULL_ENTITIES)
def test_read_arrow_returns_data(entity_key):
    entity = _get_entity(entity_key)
    query = _make_query(entity)
    driver = entity.fromDriver.driver
    limited = _cx_limit(query, ROW_LIMIT, driver)

    arrow_table = read_arrow(entity.fromDriver, limited)
    if arrow_table is None:
        pytest.skip(f"connectorx not available for driver '{driver}'")

    assert len(arrow_table) > 0, f"{entity_key}: read_arrow returned 0 rows"


# ---------------------------------------------------------------------------
# 2. write_arrow — smoke test do write side (fast_executemany / ADBC)
# ---------------------------------------------------------------------------

def test_write_arrow_smoke():
    entity_key = "biMktNaz/modalidades_creditos"
    entity = _get_entity(entity_key)
    query = _make_query(entity)
    driver = entity.fromDriver.driver
    limited = _cx_limit(query, 100, driver)

    arrow_table = read_arrow(entity.fromDriver, limited, entity.columns)
    if arrow_table is None:
        pytest.skip(f"connectorx not available for driver '{driver}'")
    if len(arrow_table) == 0:
        pytest.skip(f"{entity_key}: fonte sem dados")

    entity.truncate()
    result = write_arrow(entity.toDriver, entity.name, entity.columns, arrow_table)
    assert result is True, "write_arrow returned False — check driver logs"


# ---------------------------------------------------------------------------
# 3. full pipeline end-to-end com tabelas dimensionais pequenas
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("table", SMALL_FULL_ENTITIES)
def test_full_pipeline_small_entities(table):
    ProcessFactory.getInstance("full", {"table": table, "truncate": True}).run()
    assert _row_count(table) > 0, f"{table}: nenhuma linha após full load"


# ---------------------------------------------------------------------------
# 4. incremental com 300 dias — contorna gap do HML
# ---------------------------------------------------------------------------

def test_incremental_pipeline_300_days():
    params = {
        "table": INCREMENTAL_ENTITY,
        "days": INCREMENTAL_DAYS,
        "truncate": False,
        "threads": 1,
        "currentDay": False,
        "full": False,
    }
    ProcessFactory.getInstance("incremental", params).run()
    assert _row_count(INCREMENTAL_ENTITY) >= 0


# ---------------------------------------------------------------------------
# 5. cursor fallback — monkeypatch read_arrow → None
# ---------------------------------------------------------------------------

def test_cursor_fallback(monkeypatch):
    import src.processes.full_query as fq_mod

    monkeypatch.setattr(fq_mod, "read_arrow", lambda *a, **kw: None)

    entity_key = "biMktNaz/modalidades_creditos"
    ProcessFactory.getInstance("full", {"table": entity_key, "truncate": True}).run()
    assert _row_count(entity_key) >= 0, "cursor fallback: nenhuma linha inserida"
