"""Resume CRUD endpoints: read, upload PDF, update, download PDF.

All endpoints operate on a single resume file (resume_en.yaml).
"""

from pathlib import Path

import yaml
from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import FileResponse

from apply4job.models.resume import Resume
from apply4job.utils.config_loader import DATA_DIR, OUTPUT_DIR, load_resume
from apply4job.utils.resume_renderer import render_to_pdf
from backend.services.pdf_parser import parse_pdf_to_resume

router = APIRouter()

RESUME_LANG = "en"  # single canonical resume file: resume_en.yaml


def _save_resume_yaml(resume: Resume) -> Path:
    """Save Resume model as YAML file."""
    path = DATA_DIR / f"resume_{RESUME_LANG}.yaml"
    data = resume.model_dump()
    data["language"] = RESUME_LANG
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    return path


@router.get("", response_model=Resume)
def get_resume():
    """Return resume as JSON."""
    try:
        return load_resume(RESUME_LANG)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Resume file not found")


@router.post("/upload", response_model=Resume)
async def upload_resume(file: UploadFile):
    """Upload a PDF resume, parse it with LLM, save as YAML, return structured data."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    pdf_bytes = await file.read()
    if len(pdf_bytes) > 10 * 1024 * 1024:  # 10 MB limit
        raise HTTPException(status_code=400, detail="File too large (max 10 MB)")

    try:
        resume = parse_pdf_to_resume(pdf_bytes)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {e}")

    resume.language = RESUME_LANG
    _save_resume_yaml(resume)
    return resume


@router.put("", response_model=Resume)
def update_resume(resume: Resume):
    """Update resume from JSON body (manual edits). Saves to YAML."""
    resume.language = RESUME_LANG
    _save_resume_yaml(resume)
    return resume


@router.get("/pdf")
def download_resume_pdf():
    """Render resume YAML to PDF and return the file."""
    yaml_path = DATA_DIR / f"resume_{RESUME_LANG}.yaml"
    if not yaml_path.exists():
        raise HTTPException(status_code=404, detail="Resume file not found")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = OUTPUT_DIR / f"resume_{RESUME_LANG}.pdf"

    try:
        render_to_pdf(yaml_path, pdf_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF rendering failed: {e}")

    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename="resume.pdf",
    )
