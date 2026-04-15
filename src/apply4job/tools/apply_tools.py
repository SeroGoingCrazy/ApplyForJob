"""Tools for submitting job applications (email, etc.)."""

import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from apply4job.utils.config_loader import load_config


class EmailApplyInput(BaseModel):
    to_email: str = Field(..., description="Recipient email address (HR or hiring manager)")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body text")
    resume_path: str = Field(default="", description="Path to resume file to attach")
    cover_letter_path: str = Field(default="", description="Path to cover letter file to attach")


class EmailApplyTool(BaseTool):
    name: str = "send_application_email"
    description: str = (
        "Send a job application email with resume and cover letter attachments. "
        "Only works when dry_run is disabled in config."
    )
    args_schema: type[BaseModel] = EmailApplyInput

    def _run(
        self,
        to_email: str,
        subject: str,
        body: str,
        resume_path: str = "",
        cover_letter_path: str = "",
    ) -> str:
        config = load_config()

        # Check dry_run
        if config.get("preferences", {}).get("dry_run", True):
            result = f"[DRY RUN] Would send email to: {to_email}\n"
            result += f"Subject: {subject}\n"
            result += f"Body preview: {body[:200]}...\n"
            if resume_path:
                result += f"Attachment: {resume_path}\n"
            if cover_letter_path:
                result += f"Attachment: {cover_letter_path}\n"
            return result

        # Real send
        email_cfg = config.get("email", {})
        smtp_server = email_cfg.get("smtp_server", "smtp.gmail.com")
        smtp_port = int(email_cfg.get("smtp_port", 587))
        sender_email = email_cfg.get("sender_email", "")
        sender_password = email_cfg.get("sender_password", "")

        if not sender_email or not sender_password:
            return "Error: Email credentials not configured. Set EMAIL_USER and EMAIL_PASS in .env"

        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        # Attach files
        for filepath in [resume_path, cover_letter_path]:
            if filepath and Path(filepath).exists():
                with open(filepath, "rb") as f:
                    attachment = MIMEApplication(f.read())
                    attachment.add_header(
                        "Content-Disposition", "attachment",
                        filename=Path(filepath).name,
                    )
                    msg.attach(attachment)

        try:
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
            return f"Email sent successfully to {to_email}"
        except Exception as e:
            return f"Failed to send email: {e}"
