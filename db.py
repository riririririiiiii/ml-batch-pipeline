"""Database helpers shared by all scripts."""
import sqlite3
from pathlib import Path

from config import DB_PATH, FEATURES


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    # timeout: wait if another process (e.g. cron + scheduler) holds the lock
    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    cols = ",\n    ".join(f"{c} REAL" for c in FEATURES)
    conn.executescript(
        f"""
        CREATE TABLE IF NOT EXISTS input_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {cols}
        );
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY,              -- same id as input_data.id
            prediction INTEGER NOT NULL,
            prediction_timestamp TEXT NOT NULL,  -- UTC, ISO 8601
            FOREIGN KEY (id) REFERENCES input_data (id)
        );
        """
    )


def tables_exist(conn: sqlite3.Connection) -> bool:
    names = {
        r[0]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    }
    return {"input_data", "predictions"} <= names
