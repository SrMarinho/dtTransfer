"""Arrow-native writer with graceful degradation.

write_arrow() → ADBC (PostgreSQL/SQLite) or fast_executemany (SQL Server).
Returns True on success, False when caller should use entity.insert() fallback.
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING
from urllib.parse import quote_plus

if TYPE_CHECKING:
    import pyarrow as pa

logger = logging.getLogger("DataReplicator")

try:  # optional fast-path dep; absence forces the legacy driver path
    import pyarrow  # noqa: F401
    _HAS_PYARROW = True
except ImportError:
    _HAS_PYARROW = False


def _sanitize_arrow(arrow_table: "pa.Table") -> "pa.Table":
    """Strip null bytes from strings; cast float64 integer-valued columns to int64."""
    import pyarrow as pa  # noqa: F811
    import pyarrow.compute as pc

    new_cols = {}
    for name in arrow_table.schema.names:
        col = arrow_table.column(name)
        if pa.types.is_string(col.type) or pa.types.is_large_string(col.type):
            col = pc.replace_substring(col, pattern="\x00", replacement="")
        elif pa.types.is_floating(col.type):
            try:
                # replace NaN with null so they survive int cast
                col_clean = pc.if_else(pc.is_nan(col), None, col)
                non_null = col_clean.drop_null()
                if len(non_null) > 0:
                    as_int = pc.cast(non_null, pa.int64())
                    back = pc.cast(as_int, non_null.type)
                    if pc.all(pc.equal(non_null, back)).as_py():
                        col = pc.cast(col_clean, pa.int64())
            except Exception:
                pass
        elif pa.types.is_timestamp(col.type) and col.type.unit == "ns":
            try:
                col = col.cast(pa.timestamp("us", tz=col.type.tz), safe=False)
            except Exception:
                pass
        new_cols[name] = col
    return pa.table({n: new_cols[n] for n in arrow_table.schema.names})


def write_arrow(
    driver,
    table_name: str,
    columns: list[str],
    arrow_table: "pa.Table",
) -> bool:
    """Write Arrow table to target. Returns False → caller uses bulk_insert fallback."""
    if not _HAS_PYARROW:
        return False
    arrow_table = _sanitize_arrow(arrow_table)
    kind = getattr(driver, "driver", None)
    if kind in ("pgsql", "postgres"):
        return _adbc_write_postgres(driver, table_name, arrow_table)
    if kind == "sqlserver":
        return _fast_executemany_write(driver, table_name, columns, arrow_table)
    if kind == "sqlite":
        return _adbc_write_sqlite(driver, table_name, arrow_table)
    return False


def _pg_cast_arrow(driver, table_name: str, arrow_table: "pa.Table") -> "pa.Table":
    """Cast Arrow columns to match the PostgreSQL table schema."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import psycopg2

    try:
        conn = psycopg2.connect(
            host=driver.host, port=driver.port,
            database=driver.database, user=driver.username, password=driver.password,
        )
        cur = conn.cursor()
        cur.execute(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_name = %s ORDER BY ordinal_position",
            (table_name,),
        )
        pg_types = {row[0]: row[1] for row in cur.fetchall()}
        conn.close()
    except Exception:
        return arrow_table

    _INT_PG = {"bigint", "integer", "smallint", "int", "int2", "int4", "int8"}
    _FLOAT_PG = {"double precision", "real", "numeric", "decimal", "float"}
    _STR_PG = {"character varying", "character", "text", "varchar", "char", "bpchar"}

    new_cols = {}
    for name in arrow_table.schema.names:
        col = arrow_table.column(name)
        pg = pg_types.get(name, "")
        try:
            if pg in _INT_PG and pa.types.is_floating(col.type):
                col = pc.cast(col, pa.int64())
            elif pg in _FLOAT_PG and pa.types.is_integer(col.type):
                col = pc.cast(col, pa.float64())
            elif pg in _STR_PG and pa.types.is_floating(col.type):
                col = pc.cast(col, pa.int64())
                col = col.cast(pa.large_string())
            elif pg in _STR_PG:
                if not (pa.types.is_string(col.type) or pa.types.is_large_string(col.type)):
                    col = col.cast(pa.large_string())
        except Exception:
            pass
        new_cols[name] = col

    return pa.table({n: new_cols[n] for n in arrow_table.schema.names})


def _adbc_write_postgres(driver, table_name: str, arrow_table: "pa.Table") -> bool:
    try:
        import adbc_driver_postgresql.dbapi as adbc_pg
        arrow_table = _pg_cast_arrow(driver, table_name, arrow_table)
        user = quote_plus(driver.username or "")
        pw = quote_plus(driver.password or "")
        uri = f"postgresql://{user}:{pw}@{driver.host}:{driver.port}/{driver.database}"
        conn = adbc_pg.connect(uri)
        try:
            with conn.cursor() as cur:
                cur.adbc_ingest(table_name, arrow_table, mode="append")
            conn.commit()
        finally:
            conn.close()
        return True
    except Exception as e:
        logger.warning(f"adbc postgres write failed for {table_name}: {e}")
        return False


def _adbc_write_sqlite(driver, table_name: str, arrow_table: "pa.Table") -> bool:
    try:
        import adbc_driver_sqlite.dbapi as adbc_sq
        conn = adbc_sq.connect(driver.database)
        try:
            with conn.cursor() as cur:
                cur.adbc_ingest(table_name, arrow_table, mode="append")
            conn.commit()
        finally:
            conn.close()
        return True
    except Exception as e:
        logger.warning(f"adbc sqlite write failed for {table_name}: {e}")
        return False


def _fast_executemany_write(
    driver, table_name: str, columns: list[str], arrow_table: "pa.Table"
) -> bool:
    try:
        from src.core.reader import arrow_to_rows

        conn = driver.connection()
        cursor = conn.cursor()
        try:
            cursor.fast_executemany = True  # pyodbc; ignored by pymssql
        except AttributeError:
            pass

        col_list = ", ".join(columns)
        placeholders = ", ".join(["?"] * len(columns))
        sql = f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})"

        rows = arrow_to_rows(arrow_table)
        cursor.executemany(sql, rows)
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        logger.warning(f"fast_executemany write failed for {table_name}: {e}")
        return False
