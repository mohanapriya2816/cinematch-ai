"""SQLite storage for the watchlist. The ? marks keep queries safe from SQL injection."""
import sqlite3
from contextlib import closing

SCHEMA = """CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id INTEGER NOT NULL,
    movie_title TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)"""


def run(path, sql, params=()):
    """Run one statement. Returns (rows, number of rows changed)."""
    with closing(sqlite3.connect(path)) as connection:
        with connection:                      # saves automatically
            cursor = connection.execute(sql, params)
            return cursor.fetchall(), cursor.rowcount


def init(path):
    run(path, SCHEMA)
