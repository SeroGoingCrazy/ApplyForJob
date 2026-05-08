"""Resume suggestion endpoint."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.services.suggestion_engine import generate_suggestions

router = APIRouter()


class SuggestionRequest(BaseModel):
    job_title: str
    job_company: str = ""
    job_description: str
    resume_language: str = "zh"


class Rewrite(BaseModel):
    section: str
    before: str = ""
    after: str


class SuggestionResponse(BaseModel):
    strengths: list[str] = []
    gaps: list[str] = []
    keywords: list[str] = []
    rewrites: list[Rewrite] = []
    ats_tips: list[str] = []


@router.post("/generate", response_model=SuggestionResponse)
def generate(req: SuggestionRequest):
    try:
        data = generate_suggestions(
            job_title=req.job_title,
            job_company=req.job_company,
            job_description=req.job_description,
            resume_language=req.resume_language,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Suggestion failed: {e}")
    return data
