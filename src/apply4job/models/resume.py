from pydantic import BaseModel, Field


class ResumeItem(BaseModel):
    title: str = ""
    organization: str = ""
    date_range: str = ""
    details: list[str] = Field(default_factory=list)


class ResumeSection(BaseModel):
    section_name: str  # education / experience / skills / projects
    items: list[ResumeItem] = Field(default_factory=list)
    raw_items: list[str] = Field(default_factory=list)  # for skills 等纯列表型


class Resume(BaseModel):
    name: str
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    website: str = ""
    language: str = "zh"  # zh / en
    summary: str = ""
    sections: list[ResumeSection] = Field(default_factory=list)
