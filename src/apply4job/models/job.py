from pydantic import BaseModel, Field
from hashlib import sha256


class Job(BaseModel):
    title: str
    company: str
    location: str = ""
    url: str
    platform: str = ""  # linkedin / indeed / company_site
    salary_range: str = ""
    requirements: list[str] = Field(default_factory=list)
    description: str = ""
    match_score: float = 0.0  # 0-1, LLM 评估的匹配度

    @property
    def job_id(self) -> str:
        return sha256(self.url.encode()).hexdigest()[:16]
