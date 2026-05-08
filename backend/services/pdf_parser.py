"""Parse PDF resume into structured Resume model using PyMuPDF + LLM."""

import json
import os

import fitz  # pymupdf
from openai import OpenAI

from apply4job.models.resume import Resume
from apply4job.utils.config_loader import get_model, load_env

SYSTEM_PROMPT = """\
You are a resume parser. Given raw text extracted from a PDF resume, \
output a JSON object matching the schema below. Be precise — extract \
exactly what is in the document, do not fabricate information.

JSON Schema:
{
  "name": "string",
  "email": "string",
  "phone": "string",
  "linkedin": "string (URL or empty)",
  "website": "string (URL or empty)",
  "language": "zh or en (detect from content)",
  "summary": "string (professional summary if present, else empty)",
  "sections": [
    {
      "section_name": "education | experience | skills | projects | certifications | awards | ...",
      "items": [
        {
          "title": "string (degree, job title, project name)",
          "organization": "string (school, company, etc.)",
          "date_range": "string (e.g. 'Sep 2017 - Jun 2021')",
          "details": ["string (bullet point)"]
        }
      ],
      "raw_items": ["string (for flat-list sections like skills)"]
    }
  ]
}

Rules:
- For sections with structured entries (education, experience, projects), use "items".
- For flat-list sections (skills, certifications, languages), use "raw_items" only.
- Detect language from content: if mostly Chinese → "zh", else → "en".
- Return ONLY valid JSON, no markdown fences or extra text."""


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract plain text from PDF bytes using PyMuPDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()
    return "\n".join(pages)


def parse_pdf_to_resume(pdf_bytes: bytes) -> Resume:
    """Parse PDF bytes into a Resume model via text extraction + LLM structuring."""
    raw_text = extract_text_from_pdf(pdf_bytes)
    if not raw_text.strip():
        raise ValueError("Could not extract any text from the PDF.")

    load_env()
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
            {"role": "user", "content": raw_text},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    parsed = json.loads(resp.choices[0].message.content)
    return Resume(**parsed)
