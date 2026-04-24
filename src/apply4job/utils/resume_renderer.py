"""Render YAML resume data to PDF or DOCX format using Jinja2 templates."""

from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

TEMPLATES_DIR = Path(__file__).parent / "templates"


def _load_resume_data(yaml_path: Path) -> dict:
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def render_to_html(yaml_path: Path, template_name: str = "resume.html") -> str:
    """Render resume YAML to HTML string using Jinja2 template."""
    data = _load_resume_data(yaml_path)
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template(template_name)
    return template.render(**data)


def render_to_pdf(yaml_path: Path, output_path: Path, template_name: str = "resume.html") -> Path:
    """Render resume YAML to PDF via PyMuPDF Story (HTML → PDF)."""
    import fitz  # pymupdf

    html_content = render_to_html(yaml_path, template_name)
    story = fitz.Story(html=html_content)
    writer = fitz.DocumentWriter(str(output_path))
    mediabox = fitz.paper_rect("letter")
    where = mediabox + (50, 40, -50, -40)  # ~0.7in L/R, ~0.55in T/B
    while True:
        device = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(device)
        writer.end_page()
        if not more:
            break
    writer.close()
    return output_path


def render_to_docx(yaml_path: Path, output_path: Path) -> Path:
    """Render resume YAML to DOCX using python-docx."""
    from docx import Document
    from docx.shared import Pt, Inches

    data = _load_resume_data(yaml_path)
    doc = Document()

    # Name as title
    title = doc.add_heading(data.get("name", ""), level=0)
    title.alignment = 1  # center

    # Contact info
    contact_parts = []
    if data.get("email"):
        contact_parts.append(data["email"])
    if data.get("phone"):
        contact_parts.append(data["phone"])
    if data.get("linkedin"):
        contact_parts.append(data["linkedin"])
    if contact_parts:
        p = doc.add_paragraph(" | ".join(contact_parts))
        p.alignment = 1

    # Summary
    if data.get("summary"):
        doc.add_heading("Summary", level=1)
        doc.add_paragraph(data["summary"])

    # Sections
    for section in data.get("sections", []):
        section_name = section["section_name"].replace("_", " ").title()
        doc.add_heading(section_name, level=1)

        # Structured items (experience, education, projects)
        for item in section.get("items", []):
            p = doc.add_paragraph()
            run = p.add_run(item.get("title", ""))
            run.bold = True
            run.font.size = Pt(11)

            if item.get("organization"):
                p.add_run(f"  |  {item['organization']}")
            if item.get("date_range"):
                p.add_run(f"  |  {item['date_range']}")

            for detail in item.get("details", []):
                doc.add_paragraph(detail, style="List Bullet")

        # Raw items (skills)
        for raw_item in section.get("raw_items", []):
            doc.add_paragraph(raw_item, style="List Bullet")

    doc.save(str(output_path))
    return output_path
