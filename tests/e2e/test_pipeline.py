"""E2E tests: full pipeline (extract -> truncate -> insert)."""

import pytest
from src.factories.process_factory import ProcessFactory
from tests.conftest import get_entity, assert_query_returns

pytestmark = pytest.mark.e2e


_FULL_ENTITIES = [
    # biMktNaz - entidades pequenas (full load viavel)
    "biMktNaz/cliente",
    "biMktNaz/produto",
    # biSenior
    "biSenior/filiais",
    "biSenior/portadores",
    # biNazaria
    "biNazaria/produtos",
]

_INCREMENTAL_ENTITIES = [
    "biMktNaz/nota_fiscal",
    "biSenior/titulo_receber",
]


@pytest.mark.parametrize("entity_key", _FULL_ENTITIES)
def test_pipeline_extract_truncate_insert(entity_key):
    rows = assert_query_returns(entity_key, 10)

    entity = get_entity(entity_key)
    entity.truncate()
    entity.insert(rows)

    conn = entity.toDriver.connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {entity.name}")
        count = cursor.fetchone()[0]
        assert count == len(rows), (
            f"{entity_key}: expected {len(rows)} rows, got {count}"
        )
    finally:
        cursor.close()
        conn.close()


@pytest.mark.parametrize("entity_key", _INCREMENTAL_ENTITIES)
def test_pipeline_incremental_sample(entity_key):
    params = {
        "table": entity_key,
        "days": 7,
        "truncate": False,
        "threads": 1,
        "currentDay": False,
        "full": False,
    }
    ProcessFactory.getInstance("incremental", params).run()
