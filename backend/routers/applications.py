"""Application tracking CRUD endpoints."""

import sqlite3
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from apply4job.tools.db_tools import _get_conn as _get_raw_conn

router = APIRouter()


def _get_conn() -> sqlite3.Connection:
    """Reuse db_tools connection (ensures table exists), add row_factory."""
    conn = _get_raw_conn()
    conn.row_factory = sqlite3.Row
    return conn


class ApplicationCreate(BaseModel):
    job_id: str
    job_title: str
    company: str
    url: str = ""
    method: str = "manual"
    resume_path: str = ""
    cover_letter_path: str = ""
    notes: str = ""


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None


@router.get("/")
def list_applications(status: Optional[str] = None):
    """List all applications, optionally filtered by status."""
    conn = _get_conn()
    if status:
        rows = conn.execute(
            "SELECT * FROM applications WHERE status = ? ORDER BY applied_at DESC", (status,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM applications ORDER BY applied_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("/", status_code=201)
def create_application(app: ApplicationCreate):
    """Create a new application record."""
    conn = _get_conn()
    try:
        conn.execute(
            """INSERT INTO applications
               (job_id, job_title, company, url, applied_at, method, status, resume_path, cover_letter_path, notes)
               VALUES (?, ?, ?, ?, ?, ?, 'applied', ?, ?, ?)""",
            (
                app.job_id, app.job_title, app.company, app.url,
                datetime.now().isoformat(), app.method,
                app.resume_path, app.cover_letter_path, app.notes,
            ),
        )
        conn.commit()
        return {"message": f"Application recorded: {app.job_title} at {app.company}"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail=f"Duplicate: already applied to job_id {app.job_id}")
    finally:
        conn.close()


@router.get("/stats")
def get_stats():
    """Get application counts grouped by status."""
    conn = _get_conn()
    rows = conn.execute(
        "SELECT status, COUNT(*) as count FROM applications GROUP BY status"
    ).fetchall()
    conn.close()
    stats = {row["status"]: row["count"] for row in rows}
    stats["total"] = sum(stats.values())
    return stats


@router.patch("/{job_id}")
def update_application(job_id: str, update: ApplicationUpdate):
    """Update application status or notes."""
    conn = _get_conn()
    row = conn.execute("SELECT * FROM applications WHERE job_id = ?", (job_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Application not found")

    updates = []
    params = []
    if update.status is not None:
        updates.append("status = ?")
        params.append(update.status)
    if update.notes is not None:
        updates.append("notes = ?")
        params.append(update.notes)

    if not updates:
        conn.close()
        return {"message": "Nothing to update"}

    params.append(job_id)
    conn.execute(f"UPDATE applications SET {', '.join(updates)} WHERE job_id = ?", params)
    conn.commit()
    conn.close()
    return {"message": "Updated"}


@router.delete("/{job_id}")
def delete_application(job_id: str):
    """Delete an application record."""
    conn = _get_conn()
    cursor = conn.execute("DELETE FROM applications WHERE job_id = ?", (job_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"message": "Deleted"}
