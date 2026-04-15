"""Tools for reading, writing, and rendering resumes."""

import json
from pathlib import Path

import yaml
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from apply4job.utils.config_loader import DATA_DIR, OUTPUT_DIR


class ResumeReadInput(BaseModel):
    language: str = Field(default="zh", description="Resume language: 'zh' or 'en'")


class ResumeReadTool(BaseTool):
    name: str = "read_resume"
    description: str = (
        "Read the candidate's resume data in structured YAML format. "
        "Returns all sections: education, experience, skills, projects, summary."
    )
    args_schema: type[BaseModel] = ResumeReadInput

    def _run(self, language: str = "zh") -> str:
        resume_path = DATA_DIR / f"resume_{language}.yaml"
        if not resume_path.exists():
            return f"Resume file not found: {resume_path}"
        with open(resume_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return yaml.dump(data, allow_unicode=True, default_flow_style=False)


class ResumeWriteInput(BaseModel):
    content: str = Field(..., description="The tailored resume content as YAML string")
    job_company: str = Field(..., description="Target company name for the filename")
    job_title: str = Field(..., description="Target job title for the filename")
    language: str = Field(default="zh", description="Resume language: 'zh' or 'en'")


class ResumeWriteTool(BaseTool):
    name: str = "write_tailored_resume"
    description: str = (
        "Save a tailored resume YAML file to the output directory. "
        "The content should be a valid YAML string with the same structure as the original resume."
    )
    args_schema: type[BaseModel] = ResumeWriteInput

    def _run(self, content: str, job_company: str, job_title: str, language: str = "zh") -> str:
        # Validate YAML
        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as e:
            return f"Invalid YAML content: {e}"

        # Sanitize filename
        safe_company = "".join(c if c.isalnum() or c in "-_ " else "" for c in job_company).strip()
        safe_title = "".join(c if c.isalnum() or c in "-_ " else "" for c in job_title).strip()
        filename = f"resume_{language}_{safe_company}_{safe_title}.yaml"

        output_path = OUTPUT_DIR / "resumes" / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)

        return f"Tailored resume saved to: {output_path}"


class CoverLetterWriteInput(BaseModel):
    content: str = Field(..., description="The cover letter text content")
    job_company: str = Field(..., description="Target company name")
    job_title: str = Field(..., description="Target job title")


class CoverLetterWriteTool(BaseTool):
    name: str = "write_cover_letter"
    description: str = "Save a cover letter to the output directory as a text file."
    args_schema: type[BaseModel] = CoverLetterWriteInput

    def _run(self, content: str, job_company: str, job_title: str) -> str:
        safe_company = "".join(c if c.isalnum() or c in "-_ " else "" for c in job_company).strip()
        safe_title = "".join(c if c.isalnum() or c in "-_ " else "" for c in job_title).strip()
        filename = f"cover_letter_{safe_company}_{safe_title}.md"

        output_path = OUTPUT_DIR / "cover_letters" / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"Cover letter saved to: {output_path}"
