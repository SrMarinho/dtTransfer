"""Integration tests: query execution for all biNazaria entities."""

import pytest
from tests.conftest import (
    entities_by_workspace,
    assert_query_returns,
    assert_target_table_exists,
    assert_process_factory_instantiates,
)

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("entity", entities_by_workspace("biNazaria"))
def test_biNazaria_query_returns_rows(entity):
    assert_query_returns(entity)


@pytest.mark.parametrize("entity", entities_by_workspace("biNazaria"))
def test_biNazaria_target_table_exists(entity):
    assert_target_table_exists(entity)


@pytest.mark.parametrize("entity", entities_by_workspace("biNazaria"))
def test_biNazaria_process_factory_instantiates(entity):
    assert_process_factory_instantiates(entity)
