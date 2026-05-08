"""Simple versioned migration system for SQLite."""

import sqlite3
from pathlib import Path

# Each migration: (version, description, list_of_sql_statements)
MIGRATIONS: list[tuple[int, str, list[str]]] = [
    (
        1,
        "Add board_order and updated_at to applications",
        [
            "ALTER TABLE applications ADD COLUMN board_order INTEGER DEFAULT 0",
            "ALTER TABLE applications ADD COLUMN updated_at TEXT DEFAULT ''",
            "UPDATE applications SET updated_at = applied_at WHERE updated_at = ''",
        ],
    ),
    (
        2,
        "Create jobs table",
        [
            """CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                url TEXT DEFAULT '',
                jd_text TEXT DEFAULT '',
                location TEXT DEFAULT '',
                platform TEXT DEFAULT '',
                salary_range TEXT DEFAULT '',
                job_type TEXT DEFAULT '',
                is_remote INTEGER DEFAULT 0,
                date_posted TEXT DEFAULT '',
                scraped_at TEXT DEFAULT ''
            )""",
        ],
    ),
]


def run_migrations(db_path: Path) -> None:
    """Run all pending migrations against the database."""
    conn = sqlite3.connect(str(db_path))
    try:
        # Ensure schema_version table exists
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)"
        )
        row = conn.execute("SELECT version FROM schema_version").fetchone()
        current = row[0] if row else 0

        for version, description, statements in MIGRATIONS:
            if version <= current:
                continue
            for sql in statements:
                conn.execute(sql)
            if current == 0 and version == 1:
                conn.execute(
                    "INSERT INTO schema_version (version) VALUES (?)", (version,)
                )
            else:
                conn.execute(
                    "UPDATE schema_version SET version = ?", (version,)
                )
            conn.commit()
            current = version
            print(f"Migration {version}: {description}")
    finally:
        conn.close()
