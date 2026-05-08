import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

from apply4job.models.resume import Resume, ResumeItem, ResumeSection

# Project root: 4 levels up from this file
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
DB_DIR = PROJECT_ROOT / "db"


def load_env() -> None:
    load_dotenv(PROJECT_ROOT / ".env")


def load_config() -> dict:
    config_path = DATA_DIR / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Resolve env vars in email settings
    email_cfg = config.get("email", {})
    for key, value in email_cfg.items():
        if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
            env_var = value[2:-1]
            email_cfg[key] = os.getenv(env_var, value)

    return config


def get_model() -> str:
    """Get the LLM model name from config (LiteLLM format, e.g. 'deepseek/deepseek-chat')."""
    config = load_config()
    return config.get("preferences", {}).get("model", "deepseek/deepseek-chat")


def load_resume(language: str = "zh") -> Resume:
    resume_path = DATA_DIR / f"resume_{language}.yaml"
    with open(resume_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    sections = []
    for sec in raw.get("sections", []):
        items = [ResumeItem(**item) for item in sec.get("items", [])]
        sections.append(
            ResumeSection(
                section_name=sec["section_name"],
                items=items,
                raw_items=sec.get("raw_items", []),
            )
        )

    return Resume(
        name=raw["name"],
        email=raw.get("email", ""),
        phone=raw.get("phone", ""),
        linkedin=raw.get("linkedin", ""),
        website=raw.get("website", ""),
        language=raw.get("language", language),
        summary=raw.get("summary", ""),
        sections=sections,
    )
