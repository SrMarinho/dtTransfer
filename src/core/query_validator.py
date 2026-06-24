"""Pre-flight check: dry-run an entity's SQL without fetching rows.

Default usage:
    ok, reason = validate_query(entity)
    # ok=True/False, reason='ok' or DB error message (truncated)

Date-aware mode for incremental entities (avoids HML data-gap false positives):
    status, info = validate_query_full(entity, days_back=10, min_rows=0)
    # status ∈ {OK, EMPTY, INC_COL_INVALID, SOURCE_FAIL}
    # info: dict with row_count, max_value, error
"""

from datetime import date, timedelta
from typing import Optional, Tuple


def _substitute_placeholders(sql: str, start: date, end: date) -> str:
    return (
        sql.replace("REPLACE_START_DATE", str(start))
        .replace("REPLACE_END_DATE", str(end))
        .replace("REPLACE_UNIT_HERE", "1")
    )


def _resolve_incremental_window(entity, days_back: int) -> tuple:
    """Return (start, end, max_value, inc_col_error).

    If entity has incremental_column, run `SELECT MAX(<col>) FROM (<sql>) AS t`
    on source. Use that as anchor; subtract days_back for start.
    On column error, return inc_col_error message (entity has invalid col).
    On NULL result, return max_value=None (caller treats as EMPTY).
    """
    inc_col = getattr(entity, "incremental_column", None)
    if not inc_col:
        end = date.today()
        return end - timedelta(days=days_back), end, end, None

    raw_sql = entity.getQuery()
    wide_sql = _substitute_placeholders(raw_sql, date(1900, 1, 1), date(2999, 12, 31))
    probe_sql = f"SELECT MAX({inc_col}) FROM ({wide_sql.rstrip().rstrip(';')}) t"
    try:
        conn = entity.fromDriver.connection()
        cur = conn.cursor()
        cur.execute(probe_sql)
        row = cur.fetchone()
        cur.close()
        conn.close()
    except Exception:
        # probe failed (multi-statement SQL, ORDER BY, CTE) — fall back to default window
        end = date.today()
        return end - timedelta(days=days_back), end, end, None

    max_val = row[0] if row else None
    if max_val is None:
        return None, None, None, None

    if hasattr(max_val, "date"):
        max_date = max_val.date()
    elif isinstance(max_val, date):
        max_date = max_val
    else:
        try:
            max_date = date.fromisoformat(str(max_val)[:10])
        except Exception:
            max_date = date.today()

    return max_date - timedelta(days=days_back), max_date, max_val, None


def validate_query(entity, max_reason_len: int = 200) -> Tuple[bool, str]:
    """Legacy two-tuple API: (ok, reason)."""
    status, info = validate_query_full(entity, days_back=None, min_rows=0)
    if status == "OK":
        return True, "ok"
    if status == "EMPTY":
        return True, f"empty (rows={info.get('row_count', 0)})"
    return False, info.get("error", status)[:max_reason_len]


def validate_query_full(
    entity,
    days_back: Optional[int] = None,
    min_rows: int = 0,
) -> Tuple[str, dict]:
    """Returns (status, info) where status ∈ {OK, EMPTY, INC_COL_INVALID, SOURCE_FAIL}.

    info keys: row_count, max_value, error.
    """
    info: dict = {"row_count": None, "max_value": None, "error": None}

    try:
        raw_sql = entity.getQuery()
    except Exception as e:
        info["error"] = f"failed to load SQL: {e}"
        return "SOURCE_FAIL", info

    if days_back is not None:
        start, end, max_val, inc_err = _resolve_incremental_window(entity, days_back)
        if inc_err:
            info["error"] = inc_err
            return "INC_COL_INVALID", info
        info["max_value"] = str(max_val) if max_val is not None else None
        if max_val is None:
            info["row_count"] = 0
            return "EMPTY", info
    else:
        end = date.today()
        start = end - timedelta(days=1)

    sql = _substitute_placeholders(raw_sql, start, end)
    count_sql = f"SELECT COUNT(*) FROM ({sql.rstrip().rstrip(';')}) t"

    try:
        conn = entity.fromDriver.connection()
    except Exception as e:
        info["error"] = f"connection failed: {e}"
        return "SOURCE_FAIL", info

    try:
        cur = conn.cursor()
        cur.execute(count_sql)
        row = cur.fetchone()
        cur.close()
        count = int(row[0]) if row and row[0] is not None else 0
        info["row_count"] = count
        if count < max(min_rows, 1):
            return "EMPTY", info
        return "OK", info
    except Exception:
        # COUNT(*) wrapping failed (multi-statement SET/DECLARE, ORDER BY, CTE).
        # Fall back: execute the query directly and check if any rows come back.
        try:
            cur2 = conn.cursor()
            cur2.execute(sql)
            while cur2.description is None:
                if not cur2.nextset():
                    break
            rows = cur2.fetchmany(1)
            cur2.close()
            info["row_count"] = 1 if rows else 0
            return ("OK" if rows else "EMPTY"), info
        except Exception as e2:
            info["error"] = str(e2)
            return "SOURCE_FAIL", info
    finally:
        try:
            conn.close()
        except Exception:
            pass
