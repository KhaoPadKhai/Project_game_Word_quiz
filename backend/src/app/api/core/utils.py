import logging
import emails 
from dataclasses import dataclass
from app.api.core.config import settings
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

logger = logging.getLogger(__name__)

TEMPLATE_DIR = Path(__file__).parent / "email-templates"

jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html"]),
)



@dataclass
class EmailData:
    subject: str
    html_content: str

def render_email_template(*, template_name: str, context: dict[str, Any]) -> str:
    template = jinja_env.get_template(template_name)
    return template.render(context)

def send_email(*, email_to: str, subject: str, html_content: str) -> None:
    if not settings.emails_enabled:
        raise RuntimeError("Email is not configured: set SMTP_HOST and EMAILS_FROM_EMAIL")
    message = emails.Message(
        subject=subject,
        html=html_content,
        mail_from=(settings.EMAILS_FROM_NAME, settings.EMAILS_FROM_EMAIL),
    )
    smtp_options: dict[str, str | int | bool] = {
        "host": settings.SMTP_HOST,
        "port": settings.SMTP_PORT,
    }
    if settings.SMTP_TLS:
        smtp_options["tls"] = True
    elif settings.SMTP_SSL:
        smtp_options["ssl"] = True
    if settings.SMTP_USER:
        smtp_options["user"] = settings.SMTP_USER
    if settings.SMTP_PASSWORD:
        smtp_options["password"] = settings.SMTP_PASSWORD

        # ตรงนี้อาจมีปัญหาได้
    response = message.send(to=email_to, smtp=smtp_options)
    if response.status_code != 250:
        raise RuntimeError(
            f"Failed to send email: status={response.status_code}, error={response.error!r}"
        )
    logger.info("Email sent to %s, status=%s", email_to, response.status_code)
    
def generate_reset_password_email(*, email: str, token: str) -> EmailData:
    subject = f"{settings.PROJECT_NAME} - Password recovery"
    link = f"{settings.FRONTEND_HOST}/reset-password?token={token}"
    html_content = render_email_template(
        template_name="reset_password.html",
        context={
            "project_name": settings.PROJECT_NAME,
            "username": email,
            "link": link,
            "valid_hours": settings.EMAIL_RESET_TOKEN_EXPIRE_HOURS,
        },
    )
    return EmailData(subject=subject, html_content=html_content)