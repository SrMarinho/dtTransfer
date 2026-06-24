"""Shared fixtures and helpers for integration/e2e tests."""

import os
import pytest
from src.engine.workspace.bootstrap import bootstrap
from src.factories.entity_registry import EntityRegistry
from tests.helpers import limit_query

ROWS = 10


def all_entities() -> list[str]:
    bootstrap()
    return sorted(EntityRegistry.valid_tables())


def entities_by_workspace(ws_id: str) -> list[str]:
    bootstrap()
    return EntityRegistry.list_tables(system=ws_id)


def get_entity(key: str):
    bootstrap()
    return EntityRegistry.getInstance(key, {})


@pytest.fixture(scope="session", autouse=True)
def _suppress_telegram():
    os.environ.setdefault("SHADOW_NO_TELEGRAM", "1")


@pytest.fixture(scope="session")
def _bootstrapped():
    bootstrap()
    return True


def assert_query_returns(entity_key: str, row_limit: int = ROWS):
    """Execute the entity's query with a row limit and assert rows returned.

    Tries a 1-day window first; if no rows, retries with 30 days to handle
    HML environments where recent data may be sparse.
    """
    entity = get_entity(entity_key)
    query_template = entity.getQuery()
    assert query_template, f"{entity_key}: getQuery() returned empty"

    from datetime import date, timedelta
    today = date.today()
    driver = entity.fromDriver.driver

    windows = [
        (today - timedelta(days=1), today),
        (today - timedelta(days=30), today),
    ]

    for start, end in windows:
        query = query_template
        query = query.replace("REPLACE_START_DATE", str(start))
        query = query.replace("REPLACE_END_DATE", str(end))
        query = query.replace("REPLACE_UNIT_HERE", "1")
        query = limit_query(query, row_limit, driver)

        from src.core.reader import advance_to_resultset

        conn = entity.fromDriver.connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query)
            advance_to_resultset(cursor)
            rows = cursor.fetchmany(row_limit)
        finally:
            cursor.close()
            conn.close()

        if rows:
            return rows

    pytest.skip(f"{entity_key}: no rows returned in 30-day window (HML data gap)")


def assert_process_factory_instantiates(entity_key: str):
    """Verify ProcessFactory can build the correct process for this entity's process_type."""
    from src.factories.process_factory import ProcessFactory
    from src.engine.workspace.yaml_entity import YamlTable

    bootstrap()
    entity = EntityRegistry.getInstance(entity_key, {})

    process_type = "full"
    params: dict = {"table": entity_key, "truncate": False}

    if isinstance(entity, YamlTable):
        process_type = entity.spec.process_type

    if process_type == "incremental":
        params.update({"days": 1, "threads": 1, "currentDay": False, "full": False})
    elif process_type == "monthly":
        params.update({"months": 1, "method": "byMonth", "full": False})
    elif process_type == "unit":
        params.update({"unit": 1})

    process = ProcessFactory.getInstance(process_type, params)
    assert process is not None, f"{entity_key}: ProcessFactory returned None"


def assert_target_table_exists(entity_key: str):
    """Check that the entity's target table exists and has the expected columns.
    Skips if table doesn't exist in target database."""
    entity = get_entity(entity_key)
    table_name = entity.name

    conn = entity.toDriver.connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_name = %s ORDER BY ordinal_position",
            (table_name,),
        )
        rows = cursor.fetchall()
        if not rows:
            import pytest
            pytest.skip(
                f"{entity_key}: target table '{table_name}' not found "
                f"in {entity.toDriver.name}"
            )

        if entity.columns:
            actual_cols = {r[0].lower() for r in rows}
            expected_cols = {c.lower() for c in entity.columns}
            missing = expected_cols - actual_cols
            assert not missing, (
                f"{entity_key}: columns missing in target: {missing}"
            )
    finally:
        cursor.close()
        conn.close()

    return rows
