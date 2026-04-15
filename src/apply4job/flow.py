"""Top-level Flow orchestrating the full job hunting pipeline."""

import json
from hashlib import sha256

import yaml
from crewai.flow.flow import Flow, listen, router, start
from pydantic import BaseModel, Field

from apply4job.crews.search_crew.crew import SearchCrew
from apply4job.crews.resume_crew.crew import ResumeCrew
from apply4job.crews.apply_crew.crew import ApplyCrew
from apply4job.utils.config_loader import load_config, load_resume


class JobHuntState(BaseModel):
    # Config
    config: dict = Field(default_factory=dict)
    resume_yaml: str = ""
    resume_language: str = "zh"

    # Search results
    jobs: list[dict] = Field(default_factory=list)

    # Current job being processed
    current_index: int = 0

    # Tracking
    results: list[dict] = Field(default_factory=list)
    total_applied: int = 0
    max_applications: int = 10


class JobHuntFlow(Flow[JobHuntState]):

    @start()
    def load_config(self):
        """Load user config and resume data."""
        config = load_config()
        self.state.config = config
        self.state.max_applications = config.get("preferences", {}).get("max_applications_per_run", 10)

        # Determine resume language
        lang_pref = config.get("preferences", {}).get("language", "zh")
        lang = "zh" if "zh" in lang_pref else "en"
        self.state.resume_language = lang

        resume = load_resume(lang)
        self.state.resume_yaml = yaml.dump(resume.model_dump(), allow_unicode=True, default_flow_style=False)

        print(f"\n{'='*60}")
        print(f"Apply4Job - Automated Job Hunting System")
        print(f"{'='*60}")
        print(f"Candidate: {resume.name}")
        print(f"Target roles: {config['preferences']['target_roles']}")
        print(f"Locations: {config['preferences']['locations']}")
        print(f"Max applications: {self.state.max_applications}")
        print(f"Dry run: {config['preferences'].get('dry_run', True)}")
        print(f"{'='*60}\n")

    @listen(load_config)
    def search_jobs(self):
        """Run SearchCrew to find and analyze jobs."""
        prefs = self.state.config["preferences"]
        resume = load_resume(self.state.resume_language)

        # Collect skills from resume
        skills = []
        for section in resume.sections:
            if section.section_name == "skills":
                skills = section.raw_items

        inputs = {
            "target_roles": ", ".join(prefs["target_roles"]),
            "locations": ", ".join(prefs["locations"]),
            "keywords": ", ".join(prefs.get("keywords", [])),
            "platforms": ", ".join(prefs.get("platforms", ["indeed", "linkedin"])),
            "country": prefs.get("country_indeed", "usa"),
            "candidate_name": resume.name,
            "candidate_summary": resume.summary,
            "candidate_skills": ", ".join(skills[:10]),
            "experience_years": str(prefs.get("experience_years", 0)),
        }

        print("\n[Phase 1] Searching for jobs...")
        result = SearchCrew().crew().kickoff(inputs=inputs)

        # Try to parse the analyzed jobs from the result
        try:
            raw = result.raw if hasattr(result, "raw") else str(result)
            # Try to extract JSON array from the output
            start_idx = raw.find("[")
            end_idx = raw.rfind("]") + 1
            if start_idx >= 0 and end_idx > start_idx:
                jobs = json.loads(raw[start_idx:end_idx])
                self.state.jobs = jobs
                print(f"\n[Phase 1] Found {len(jobs)} matching jobs")
            else:
                print(f"\n[Phase 1] Could not parse structured jobs, storing raw result")
                self.state.jobs = [{"title": "parse_error", "raw_result": raw}]
        except (json.JSONDecodeError, Exception) as e:
            print(f"\n[Phase 1] Warning: Could not parse jobs JSON: {e}")
            self.state.jobs = [{"title": "parse_error", "raw_result": str(result)}]

    @router(search_jobs)
    def check_jobs(self):
        """Route based on whether jobs were found."""
        if not self.state.jobs or (len(self.state.jobs) == 1 and self.state.jobs[0].get("title") == "parse_error"):
            return "no_jobs"
        self.state.current_index = 0
        return "process_next_job"

    @listen("process_next_job")
    def optimize_resume(self):
        """Run ResumeCrew to tailor resume for current job."""
        job = self.state.jobs[self.state.current_index]
        resume = load_resume(self.state.resume_language)

        print(f"\n[Phase 2] Optimizing resume for: {job.get('title', 'N/A')} @ {job.get('company', 'N/A')}")

        inputs = {
            "job_title": job.get("title", ""),
            "job_company": job.get("company", ""),
            "job_requirements": json.dumps(job.get("requirements", []), ensure_ascii=False),
            "job_description": job.get("description", ""),
            "resume_yaml": self.state.resume_yaml,
            "resume_language": self.state.resume_language,
            "candidate_name": resume.name,
            "candidate_summary": resume.summary,
        }

        result = ResumeCrew().crew().kickoff(inputs=inputs)
        raw = result.raw if hasattr(result, "raw") else str(result)

        # Store paths from result
        job["resume_path"] = raw  # The task returns the file path
        job["cover_letter_path"] = ""

        # Try to extract paths from the output
        for line in raw.split("\n"):
            if "resume" in line.lower() and ("output/" in line or "resumes/" in line):
                job["resume_path"] = line.strip()
            if "cover_letter" in line.lower() and ("output/" in line or "cover_letters/" in line):
                job["cover_letter_path"] = line.strip()

    @listen(optimize_resume)
    def apply_to_job(self):
        """Run ApplyCrew to submit the application."""
        job = self.state.jobs[self.state.current_index]
        resume = load_resume(self.state.resume_language)

        job_url = job.get("url", job.get("job_url", ""))
        job_id = sha256(job_url.encode()).hexdigest()[:16] if job_url else sha256(
            f"{job.get('title', '')}{job.get('company', '')}".encode()
        ).hexdigest()[:16]

        print(f"\n[Phase 3] Applying to: {job.get('title', 'N/A')} @ {job.get('company', 'N/A')}")

        inputs = {
            "job_title": job.get("title", ""),
            "job_company": job.get("company", ""),
            "job_url": job_url,
            "job_id": job_id,
            "contact_email": ", ".join(job.get("emails", [])) if job.get("emails") else "",
            "resume_path": job.get("resume_path", ""),
            "cover_letter_path": job.get("cover_letter_path", ""),
            "candidate_name": resume.name,
        }

        result = ApplyCrew().crew().kickoff(inputs=inputs)
        raw = result.raw if hasattr(result, "raw") else str(result)

        self.state.results.append({
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "result": raw[:200],
        })
        self.state.total_applied += 1

    @router(apply_to_job)
    def next_or_done(self):
        """Check if there are more jobs to process."""
        self.state.current_index += 1
        if (
            self.state.current_index < len(self.state.jobs)
            and self.state.total_applied < self.state.max_applications
        ):
            return "process_next_job"
        return "summary"

    @listen("summary")
    def generate_report(self):
        """Print final summary report."""
        print(f"\n{'='*60}")
        print(f"APPLICATION SUMMARY")
        print(f"{'='*60}")
        print(f"Total jobs found: {len(self.state.jobs)}")
        print(f"Total applications: {self.state.total_applied}")
        print(f"\nResults:")
        for i, r in enumerate(self.state.results, 1):
            print(f"  {i}. {r['title']} @ {r['company']}")
            print(f"     -> {r['result'][:100]}")
        print(f"{'='*60}\n")

    @listen("no_jobs")
    def handle_no_jobs(self):
        """Handle case when no matching jobs are found."""
        print("\n[!] No matching jobs found.")
        print("Suggestions:")
        print("  - Broaden your search terms in data/config.yaml")
        print("  - Add more locations or try 'Remote'")
        print("  - Reduce minimum salary requirement")
        print("  - Try different platforms")
