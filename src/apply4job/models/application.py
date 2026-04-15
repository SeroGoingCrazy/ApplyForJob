from datetime import datetime
from pydantic import BaseModel, Field


class Application(BaseModel):
    job_id: str
    job_title: str
    company: str
    url: str = ""
    applied_at: datetime = Field(default_factory=datetime.now)
    method: str = ""  # email / form / platform
    status: str = "applied"  # applied / rejected / interview / offer
    resume_path: str = ""
    cover_letter_path: str = ""
    notes: str = ""
