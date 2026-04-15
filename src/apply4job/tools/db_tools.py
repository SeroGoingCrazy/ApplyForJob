"""SQLite-based application tracking tools."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from apply4job.utils.config_loader import DB_DIR

DB_PATH = DB_DIR / "applications.db"


def _get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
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
    return conn


class RecordApplicationInput(BaseModel):
    job_id: str = Field(..., description="Unique job ID (hash of URL)")
    job_title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    url: str = Field(default="", description="Job posting URL")
    method: str = Field(default="email", description="Application method: email, form, platform")
    resume_path: str = Field(default="", description="Path to the tailored resume used")
    cover_letter_path: str = Field(default="", description="Path to the cover letter used")
    notes: str = Field(default="", description="Additional notes")


class RecordApplicationTool(BaseTool):
    name: str = "record_application"
    description: str = "Record a job application to the tracking database to prevent duplicates and track status."
    args_schema: type[BaseModel] = RecordApplicationInput

    def _run(
        self,
        job_id: str,
        job_title: str,
        company: str,
        url: str = "",
        method: str = "email",
        resume_path: str = "",
        cover_letter_path: str = "",
        notes: str = "",
    ) -> str:
        conn = _get_conn()
        try:
            conn.execute(
                """INSERT INTO applications
                   (job_id, job_title, company, url, applied_at, method, status, resume_path, cover_letter_path, notes)
                   VALUES (?, ?, ?, ?, ?, ?, 'applied', ?, ?, ?)""",
                (job_id, job_title, company, url, datetime.now().isoformat(), method, resume_path, cover_letter_path, notes),
            )
            conn.commit()
            return f"Application recorded: {job_title} at {company}"
        except sqlite3.IntegrityError:
            return f"Already applied: {job_title} at {company} (duplicate job_id: {job_id})"
        finally:
            conn.close()


class CheckDuplicateInput(BaseModel):
    job_id: str = Field(..., description="Job ID to check")


class CheckDuplicateTool(BaseTool):
    name: str = "check_duplicate_application"
    description: str = "Check if we have already applied to a specific job to avoid duplicate applications."
    args_schema: type[BaseModel] = CheckDuplicateInput

    def _run(self, job_id: str) -> str:
        conn = _get_conn()
        row = conn.execute("SELECT job_title, company, applied_at FROM applications WHERE job_id = ?", (job_id,)).fetchone()
        conn.close()
        if row:
            return f"DUPLICATE: Already applied to '{row[0]}' at '{row[1]}' on {row[2]}"
        return "NOT_APPLIED: This job has not been applied to yet."


class ListApplicationsTool(BaseTool):
    name: str = "list_applications"
    description: str = "List all recorded job applications with their status."

    def _run(self) -> str:
        conn = _get_conn()
        rows = conn.execute(
            "SELECT job_title, company, applied_at, method, status FROM applications ORDER BY applied_at DESC"
        ).fetchall()
        conn.close()
        if not rows:
            return "No applications recorded yet."
        lines = [f"Total: {len(rows)} applications\n"]
        for title, company, applied_at, method, status in rows:
            lines.append(f"- [{status}] {title} @ {company} | {method} | {applied_at}")
        return "\n".join(lines)
