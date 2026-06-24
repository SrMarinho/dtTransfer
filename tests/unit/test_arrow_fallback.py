"""Fallback contract for the optional fast-path deps (connectorx/pyarrow/adbc).

When the Arrow stack is unavailable, the new engine must degrade to the legacy
cursor + entity.insert path instead of raising. These tests pin that contract
at the reader/writer boundary.
"""
from unittest.mock import MagicMock

from src.core import reader, writer


def _mssql_driver():
    d = MagicMock()
    d.driver = "sqlserver"
    d.username = "user"
    d.password = "pw"
    d.host = "localhost"
    d.port = 1433
    d.database = "db"
    return d


# --- reader.read_arrow ---------------------------------------------------

def test_read_arrow_returns_none_when_connectorx_absent(monkeypatch):
    monkeypatch.setattr(reader, "_HAS_CX", False)
    assert reader.read_arrow(_mssql_driver(), "SELECT 1") is None


def test_read_arrow_v1_returns_none_when_connectorx_absent(monkeypatch):
    monkeypatch.setattr(reader, "_HAS_CX", False)
    assert reader.read_arrow_v1(_mssql_driver(), "SELECT 1") is None


def test_read_arrow_returns_none_on_unsupported_driver(monkeypatch):
    monkeypatch.setattr(reader, "_HAS_CX", True)
    d = _mssql_driver()
    d.driver = "oracle"  # no connectorx conn string → None, no crash
    assert reader.read_arrow(d, "SELECT 1") is None


def test_read_arrow_never_raises_on_bad_driver(monkeypatch):
    """A malformed driver must yield None (fallback), not propagate an error."""
    monkeypatch.setattr(reader, "_HAS_CX", True)
    broken = MagicMock()
    broken.driver = "sqlserver"
    broken.username = object()  # quote_plus would raise; must be swallowed
    assert reader.read_arrow(broken, "SELECT 1") is None


# --- writer.write_arrow --------------------------------------------------

def test_write_arrow_returns_false_when_pyarrow_absent(monkeypatch):
    monkeypatch.setattr(writer, "_HAS_PYARROW", False)
    # arrow_table is never touched when pyarrow is missing
    assert writer.write_arrow(_mssql_driver(), "t", ["a"], object()) is False


def test_write_arrow_does_not_sanitize_when_pyarrow_absent(monkeypatch):
    monkeypatch.setattr(writer, "_HAS_PYARROW", False)
    called = {"sanitize": False}
    monkeypatch.setattr(
        writer, "_sanitize_arrow",
        lambda t: called.__setitem__("sanitize", True) or t,
    )
    writer.write_arrow(_mssql_driver(), "t", ["a"], object())
    assert called["sanitize"] is False


def test_write_arrow_returns_false_for_unsupported_driver(monkeypatch):
    monkeypatch.setattr(writer, "_HAS_PYARROW", True)
    monkeypatch.setattr(writer, "_sanitize_arrow", lambda t: t)
    d = _mssql_driver()
    d.driver = "oracle"
    assert writer.write_arrow(d, "t", ["a"], MagicMock()) is False
