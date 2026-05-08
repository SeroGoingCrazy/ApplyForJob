"""Centralized SQLite connection management for FastAPI."""

import sqlite3
from collections.abc import Generator

from apply4job.utils.config_loader import DB_DIR

from .migrations import run_migrations

DB_PATH = DB_DIR / "applications.db"


def init_db() -> None:
    """Ensure the database exists, tables are created, and migrations are applied."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Ensure base table exists (same as db_tools._get_conn)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            job_id TEXT PRIMARY KEY,
            job_title TEXT NOT NULL,
            company TEXT NOT NULL,
            url TEXT,
            applied_at TEXT NOT NULL,
            method TEXT,
            status TEXT DEFAULT 'applied',
            resume_path TEXT,
            cover_letter_path TEXT,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()
    # Run versioned migrations
    run_migrations(DB_PATH)


def get_db() -> sqlite3.Connection:
    """Create a new connection with row_factory and WAL mode."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def get_db_conn() -> Generator[sqlite3.Connection]:
    """FastAPI dependency that yields a connection and closes it after the request."""
    conn = get_db()
    try:
        yield conn
    finally:
        conn.close()
