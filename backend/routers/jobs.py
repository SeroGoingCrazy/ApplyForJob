"""Job search and JD scraping endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()


# ── Request / Response schemas ──────────────────────────

class JobSearchRequest(BaseModel):
    search_term: str
    location: str = ""
    site_name: list[str] = Field(default=["indeed", "linkedin", "google"])
    results_wanted: int = Field(default=15, ge=1, le=100)
    job_type: str | None = None
    is_remote: bool = False
    hours_old: int | None = 72
    country_indeed: str = "usa"


class JobResult(BaseModel):
    job_id: str
    title: str
    company: str
    location: str
    url: str
    platform: str
    salary_range: str
    job_type: str
    is_remote: bool
    date_posted: str
    description: str


class JobSearchResponse(BaseModel):
    total: int
    jobs: list[JobResult]


class ScrapeJdRequest(BaseModel):
    url: str


class ScrapeJdResponse(BaseModel):
    title: str
    company: str
    description: str
    blocked: bool = False


# ── Endpoints ───────────────────────────────────────────

@router.post("/search", response_model=JobSearchResponse)
def search_jobs(req: JobSearchRequest):
    """Search jobs across multiple platforms using jobspy."""
    from hashlib import sha256
    from jobspy import scrape_jobs

    kwargs: dict = {
        "search_term": req.search_term,
        "site_name": req.site_name,
        "results_wanted": req.results_wanted,
        "country_indeed": req.country_indeed,
        "verbose": 0,
        "linkedin_fetch_description": True,
        "description_format": "markdown",
    }
    if req.location:
        kwargs["location"] = req.location
    if req.job_type:
        kwargs["job_type"] = req.job_type
    if req.is_remote:
        kwargs["is_remote"] = True
    if req.hours_old is not None:
        kwargs["hours_old"] = req.hours_old

    try:
        df = scrape_jobs(**kwargs)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Job search failed: {e}")

    if df.empty:
        return JobSearchResponse(total=0, jobs=[])

    jobs: list[JobResult] = []
    for _, row in df.iterrows():
        url = str(row.get("job_url", ""))
        salary_parts = []
        min_amt = row.get("min_amount")
        max_amt = row.get("max_amount")
        currency = row.get("currency", "")
        if min_amt or max_amt:
            salary_parts = [
                str(min_amt or "?"),
                "-",
                str(max_amt or "?"),
                str(currency),
            ]

        jobs.append(JobResult(
            job_id=sha256(url.encode()).hexdigest()[:16],
            title=str(row.get("title", "")),
            company=str(row.get("company", "")),
            location=str(row.get("location", "")),
            url=url,
            platform=str(row.get("site", "")),
            salary_range=" ".join(salary_parts),
            job_type=str(row.get("job_type", "")),
            is_remote=bool(row.get("is_remote", False)),
            date_posted=str(row.get("date_posted", "")),
            description=str(row.get("description", "")),
        ))

    return JobSearchResponse(total=len(jobs), jobs=jobs)


@router.post("/scrape-jd", response_model=ScrapeJdResponse)
async def scrape_jd(req: ScrapeJdRequest):
    """Scrape full job description from a job posting URL."""
    from backend.services.jd_scraper import scrape_job_description

    try:
        result = await scrape_job_description(req.url)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"JD scraping failed: {e}")

    return result
