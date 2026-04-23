"""Resume CRUD endpoints."""

from fastapi import APIRouter, HTTPException

from apply4job.models.resume import Resume
from apply4job.utils.config_loader import load_resume

router = APIRouter()


@router.get("/{lang}", response_model=Resume)
def get_resume(lang: str):
    """Return resume as JSON for the given language (zh/en)."""
    if lang not in ("zh", "en"):
        raise HTTPException(status_code=400, detail="lang must be 'zh' or 'en'")
    try:
        return load_resume(lang)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Resume file for '{lang}' not found")
