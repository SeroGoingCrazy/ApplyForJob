"""Job search tools wrapping the JobSpy library (same backend as job-search-mcp)."""

from typing import Optional

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class JobSearchInput(BaseModel):
    search_term: str = Field(..., description="Job search keywords, e.g. 'Python Backend Engineer'")
    location: str = Field(default="", description="Job location, e.g. 'Shanghai' or 'Remote'")
    site_name: list[str] = Field(
        default=["indeed", "linkedin", "google"],
        description="Platforms to search: linkedin, indeed, google, glassdoor, zip_recruiter, bayt, naukri, bdjobs",
    )
    results_wanted: int = Field(default=15, description="Number of results per platform (1-100)")
    job_type: Optional[str] = Field(default=None, description="fulltime, parttime, internship, contract")
    is_remote: bool = Field(default=False, description="Filter remote jobs only")
    hours_old: Optional[int] = Field(default=72, description="Only show jobs posted within this many hours")
    country_indeed: str = Field(default="usa", description="Country code for Indeed/Glassdoor")


class JobSearchTool(BaseTool):
    name: str = "job_search"
    description: str = (
        "Search for job listings across multiple platforms (Indeed, LinkedIn, Glassdoor, Google Jobs, etc). "
        "Returns structured job data including title, company, location, URL, salary, and description."
    )
    args_schema: type[BaseModel] = JobSearchInput

    def _run(
        self,
        search_term: str,
        location: str = "",
        site_name: list[str] | None = None,
        results_wanted: int = 15,
        job_type: str | None = None,
        is_remote: bool = False,
        hours_old: int | None = 72,
        country_indeed: str = "usa",
    ) -> str:
        from jobspy import scrape_jobs

        if site_name is None:
            site_name = ["indeed", "linkedin", "google"]

        kwargs = {
            "search_term": search_term,
            "site_name": site_name,
            "results_wanted": results_wanted,
            "country_indeed": country_indeed,
            "verbose": 0,
        }
        if location:
            kwargs["location"] = location
        if job_type:
            kwargs["job_type"] = job_type
        if is_remote:
            kwargs["is_remote"] = True
        if hours_old is not None:
            kwargs["hours_old"] = hours_old

        try:
            jobs_df = scrape_jobs(**kwargs)
        except Exception as e:
            return f"Error searching jobs: {e}"

        if jobs_df.empty:
            return "No jobs found. Try broader search terms or different platforms."

        # Convert to list of dicts, keep key columns
        keep_cols = [
            "title", "company", "location", "job_url", "site",
            "job_type", "is_remote", "salary_source",
            "min_amount", "max_amount", "currency",
            "date_posted", "description",
        ]
        existing_cols = [c for c in keep_cols if c in jobs_df.columns]
        result_df = jobs_df[existing_cols].fillna("")

        jobs_list = result_df.to_dict(orient="records")

        # Format output
        output_lines = [f"Found {len(jobs_list)} jobs:\n"]
        for i, job in enumerate(jobs_list, 1):
            output_lines.append(f"--- Job {i} ---")
            output_lines.append(f"Title: {job.get('title', 'N/A')}")
            output_lines.append(f"Company: {job.get('company', 'N/A')}")
            output_lines.append(f"Location: {job.get('location', 'N/A')}")
            output_lines.append(f"URL: {job.get('job_url', 'N/A')}")
            output_lines.append(f"Platform: {job.get('site', 'N/A')}")
            if job.get("min_amount") or job.get("max_amount"):
                output_lines.append(
                    f"Salary: {job.get('min_amount', '?')}-{job.get('max_amount', '?')} {job.get('currency', '')}"
                )
            if job.get("date_posted"):
                output_lines.append(f"Posted: {job['date_posted']}")
            desc = str(job.get("description", ""))
            if desc:
                output_lines.append(f"Description: {desc[:500]}...")
            output_lines.append("")

        return "\n".join(output_lines)
