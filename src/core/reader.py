"""ConnectorX-based reader with cursor fallback.

read_arrow()  → PyArrow Table via ConnectorX (None if unsupported/failed)
arrow_batches() → chunk iterator over an Arrow Table
arrow_to_rows() → convert Arrow batch to list[tuple] for executemany
"""
from __future__ import annotations

import logging
from typing import Iterator, Optional, TYPE_CHECKING
from urllib.parse import quote_plus

if TYPE_CHECKING:
    import pyarrow as pa

logger = logging.getLogger("DataReplicator")

try:  # optional fast-path deps; absence forces the cursor/legacy path
    import connectorx  # noqa: F401
    import pyarrow  # noqa: F401
    _HAS_CX = True
except ImportError:
    _HAS_CX = False


def _build_cx_conn_str(driver) -> Optional[str]:
    user = quote_plus(driver.username or "")
    pw = quote_plus(driver.password or "")
    host = driver.host or "localhost"
    port = driver.port or ""
    db = driver.database or ""

    if getattr(driver, "driver", None) in ("pgsql", "postgres"):
        return f"postgresql://{user}:{pw}@{host}:{port}/{db}"
    if getattr(driver, "driver", None) == "sqlserver":
        return f"mssql://{user}:{pw}@{host}:{port}/{db}"
    return None


def read_arrow_v1(driver, query: str, columns: list[str] | None = None) -> Optional["pa.Table"]:
    """ConnectorX read using return_type='arrow' (legacy Arrow format)."""
    if not _HAS_CX:
        return None
    try:
        conn_str = _build_cx_conn_str(driver)
        if conn_str is None:
            return None
        import connectorx as cx
        table = cx.read_sql(conn_str, query, return_type="arrow", protocol="binary")
        if columns:
            schema_lower = {n.lower(): n for n in table.schema.names}
            wanted = [schema_lower[c.lower()] for c in columns if c.lower() in schema_lower]
            if wanted:
                table = table.select(wanted)
        return table
    except Exception as e:
        logger.warning(f"connectorx arrow read failed: {e}")
        return None


def read_arrow(driver, query: str, columns: list[str] | None = None) -> Optional["pa.Table"]:
    """Read query via ConnectorX into an Arrow Table.

    Returns None when the driver is unsupported (oracle, sqlite, legacy enums)
    or when ConnectorX raises any error — caller should fall back to cursor.
    """
    if not _HAS_CX:
        return None
    try:
        conn_str = _build_cx_conn_str(driver)
        if conn_str is None:
            return None
        import connectorx as cx
        table = cx.read_sql(conn_str, query, return_type="arrow2", protocol="binary")
        if columns:
            schema_lower = {n.lower(): n for n in table.schema.names}
            wanted = [schema_lower[c.lower()] for c in columns if c.lower() in schema_lower]
            if wanted:
                table = table.select(wanted)
        return table
    except Exception as e:
        logger.warning(f"connectorx read failed, falling back to cursor: {e}")
        return None


def advance_to_resultset(cursor) -> bool:
    """Advance a cursor past leading non-row statements to the first result set.

    Multi-statement SQL (e.g. ``DROP TABLE``; ``SELECT ... INTO #tmp``; ``SELECT``)
    leaves the cursor on a statement with no result. ``cursor.description`` is
    ``None`` for those; skip them via ``nextset()`` until a row-returning set is
    found. Returns False when no result set exists. No-op for single SELECTs.
    """
    while True:
        if getattr(cursor, "description", None) is not None:
            return True
        try:
            if not cursor.nextset():
                return False
        except Exception:
            return False


def arrow_batches(arrow_table: "pa.Table", batch_size: int) -> Iterator["pa.Table"]:
    """Yield slices of an Arrow Table of at most batch_size rows."""
    total = len(arrow_table)
    for offset in range(0, max(total, 1), batch_size):
        yield arrow_table.slice(offset, batch_size)


def arrow_to_rows(arrow_table: "pa.Table") -> list[tuple]:
    """Convert Arrow Table to list[tuple] compatible with cursor.executemany."""
    d = arrow_table.to_pydict()
    if not d:
        return []
    return list(zip(*d.values()))
