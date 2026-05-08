"""Generate resume optimization suggestions by directly calling an LLM."""

import json
import os

import yaml
from openai import OpenAI

from apply4job.utils.config_loader import get_model, load_env, load_resume

SYSTEM_PROMPT = """\
You are a career coach who tailors resumes to specific job postings.
Compare the candidate's resume against the job description and produce
a structured analysis. Return ONLY valid JSON, no markdown fences.

JSON Schema:
{
  "strengths": ["string (matching skill or experience)"],
  "gaps": ["string (missing or weak area)"],
  "keywords": ["string (JD keyword that should appear in resume)"],
  "rewrites": [
    {
      "section": "string (which resume section)",
      "before": "string (original bullet, may be empty if it's a new bullet)",
      "after": "string (rewritten / suggested bullet)"
    }
  ],
  "ats_tips": ["string (ATS optimization advice)"]
}

Rules:
- Be specific and reference concrete items from the resume.
- Do not fabricate experience the candidate doesn't have.
- Match the language of the resume for "after" rewrites.
- 4-8 items per list is plenty; quality over quantity.
"""


def _resume_to_yaml(resume) -> str:
    """Dump the loaded Resume model back to YAML for the prompt."""
    return yaml.safe_dump(resume.model_dump(), allow_unicode=True, sort_keys=False)


def generate_suggestions(
    job_title: str,
    job_company: str,
    job_description: str,
    resume_language: str = "zh",
) -> dict:
    """Send resume + JD to the LLM and return parsed suggestion JSON."""
    load_env()
    resume = load_resume(resume_language)
    resume_yaml = _resume_to_yaml(resume)

    user_prompt = (
        f"Job Title: {job_title}\n"
        f"Company: {job_company}\n"
        f"Job Description:\n{job_description}\n\n"
        f"Candidate Resume (YAML):\n{resume_yaml}"
    )

    model = get_model()
    if model.startswith("deepseek/"):
        client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
        )
        model = model.split("/", 1)[1]
    else:
        client = OpenAI()

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    return json.loads(resp.choices[0].message.content)
