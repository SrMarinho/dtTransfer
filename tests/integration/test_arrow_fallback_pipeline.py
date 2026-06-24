"""End-to-end fallback wiring through FullQuery.

Proves the process degrades to the legacy cursor + entity.insert path when the
Arrow fast-path is unavailable or the Arrow write fails, using real pyarrow
objects for the conversion path.
"""
from unittest.mock import MagicMock

import pytest

from src.processes import full_query as fq
from src.processes.full_query import FullQuery
from src.processes.params import FullQueryParams


def _make_table(rows):
    table = MagicMock()
    table.name = "test_table"
    table.columns = []
    table.getQuery.return_value = "SELECT 1"
    conn = MagicMock()
    cursor = MagicMock()
    cursor.fetchmany.side_effect = [rows, []]
    conn.cursor.return_value = cursor
    table.fromDriver.connection.return_value = conn
    return table, cursor


def test_pipeline_uses_cursor_when_connectorx_absent(monkeypatch):
    monkeypatch.setattr("src.core.reader._HAS_CX", False)
    rows = [(1, "a"), (2, "b")]
    table, cursor = _make_table(rows)

    result = FullQuery(table, FullQueryParams(), logger=MagicMock()).run()

    assert result is True
    cursor.fetchmany.assert_called()       # cursor path taken
    table.insert.assert_called_once_with(rows)


def test_pipeline_falls_back_to_insert_when_arrow_write_fails(monkeypatch):
    pa = pytest.importorskip("pyarrow")
    arrow_table = pa.table({"id": [1, 2], "name": ["a", "b"]})

    # read returns a real Arrow table, but the Arrow write path refuses → insert
    monkeypatch.setattr(fq, "read_arrow", lambda *a, **k: arrow_table)
    monkeypatch.setattr(fq, "write_arrow", lambda *a, **k: False)

    table, _ = _make_table([])
    table.columns = ["id", "name"]

    result = FullQuery(table, FullQueryParams(), logger=MagicMock()).run()

    assert result is True
    table.insert.assert_called_once()
    inserted = list(table.insert.call_args[0][0])
    assert inserted == [(1, "a"), (2, "b")]
