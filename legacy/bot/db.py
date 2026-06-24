import sqlite3
import os
from contextlib import closing
from typing import Optional

_DEFAULT_DB = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".local", "bot.db")


def _db_path() -> str:
    return os.getenv("BOT_DB_PATH", _DEFAULT_DB)


def init_db(path: Optional[str] = None) -> None:
    resolved = path or _db_path()
    os.makedirs(os.path.dirname(resolved), exist_ok=True)
    with closing(sqlite3.connect(resolved)) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS telegram_state (
            key   TEXT PRIMARY KEY,
            value TEXT
        );
    """)
        conn.commit()


def get_connection() -> sqlite3.Connection:
    path = _db_path()
    if not os.path.exists(path):
        init_db(path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn
