"""Application tracking CRUD endpoints."""

import sqlite3
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.db.connection import get_db_conn

router = APIRouter()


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
    board_order: Optional[int] = None


class ReorderItem(BaseModel):
    job_id: str
    status: str
    board_order: int


@router.get("/")
def list_applications(
    status: Optional[str] = None,
    conn: sqlite3.Connection = Depends(get_db_conn),
):
    if status:
        rows = conn.execute(
            "SELECT * FROM applications WHERE status = ? ORDER BY board_order ASC, applied_at DESC",
            (status,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM applications ORDER BY board_order ASC, applied_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/", status_code=201)
def create_application(
    app: ApplicationCreate,
    conn: sqlite3.Connection = Depends(get_db_conn),
):
    # Get the next board_order for 'applied' status
    row = conn.execute(
        "SELECT COALESCE(MAX(board_order), -1) + 1 FROM applications WHERE status = 'applied'"
    ).fetchone()
    next_order = row[0]
    now = datetime.now().isoformat()
    try:
        conn.execute(
            """INSERT INTO applications
               (job_id, job_title, company, url, applied_at, method, status,
                resume_path, cover_letter_path, notes, board_order, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, 'applied', ?, ?, ?, ?, ?)""",
            (
                app.job_id, app.job_title, app.company, app.url,
                now, app.method,
                app.resume_path, app.cover_letter_path, app.notes,
                next_order, now,
            ),
        )
        conn.commit()
        return {"message": f"Application recorded: {app.job_title} at {app.company}"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail=f"Duplicate: already applied to job_id {app.job_id}")


@router.get("/stats")
def get_stats(conn: sqlite3.Connection = Depends(get_db_conn)):
    rows = conn.execute(
        "SELECT status, COUNT(*) as count FROM applications GROUP BY status"
    ).fetchall()
    stats = {row["status"]: row["count"] for row in rows}
    stats["total"] = sum(stats.values())
    return stats


@router.patch("/reorder")
def reorder_applications(
    updates: list[ReorderItem],
    conn: sqlite3.Connection = Depends(get_db_conn),
):
    now = datetime.now().isoformat()
    for item in updates:
        conn.execute(
            "UPDATE applications SET status = ?, board_order = ?, updated_at = ? WHERE job_id = ?",
            (item.status, item.board_order, now, item.job_id),
        )
    conn.commit()
    return {"message": f"Reordered {len(updates)} applications"}


@router.patch("/{job_id}")
def update_application(
    job_id: str,
    update: ApplicationUpdate,
    conn: sqlite3.Connection = Depends(get_db_conn),
):
    row = conn.execute("SELECT * FROM applications WHERE job_id = ?", (job_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")

    updates = []
    params = []
    if update.status is not None:
        updates.append("status = ?")
        params.append(update.status)
    if update.notes is not None:
        updates.append("notes = ?")
        params.append(update.notes)
    if update.board_order is not None:
        updates.append("board_order = ?")
        params.append(update.board_order)

    if not updates:
        return {"message": "Nothing to update"}

    updates.append("updated_at = ?")
    params.append(datetime.now().isoformat())
    params.append(job_id)
    conn.execute(f"UPDATE applications SET {', '.join(updates)} WHERE job_id = ?", params)
    conn.commit()
    return {"message": "Updated"}


@router.delete("/{job_id}")
def delete_application(
    job_id: str,
    conn: sqlite3.Connection = Depends(get_db_conn),
):
    cursor = conn.execute("DELETE FROM applications WHERE job_id = ?", (job_id,))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"message": "Deleted"}
