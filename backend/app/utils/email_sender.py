"""
ai-interview-coach/backend/app/utils/email_sender.py

SMTP email sending utility.
Supports Gmail, SendGrid SMTP, Mailgun SMTP, and any STARTTLS/SSL server.

Usage
-----
    from app.utils.email_sender import send_email
    send_email(
        to_email="user@example.com",
        to_name="John Doe",
        subject="Your weekly report",
        html_body=html,
        text_body=text,
    )
"""
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from app.core.config import settings
from app.core.logging import logger


def send_email(
    to_email: str,
    to_name: str,
    subject: str,
    html_body: str,
    text_body: str,
    from_name: Optional[str] = None,
    from_email: Optional[str] = None,
) -> bool:
    """
    Send a multipart (HTML + plain-text) email.

    Returns True on success, False if SMTP is not configured or sending fails.
    Does NOT raise — logging only.
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning(
            "Email not sent — SMTP_USER / SMTP_PASSWORD not configured. "
            f"Would have sent '{subject}' to {to_email}"
        )
        return False

    _from_name = from_name or settings.SMTP_FROM_NAME
    _from_email = from_email or settings.SMTP_FROM_EMAIL

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{_from_name} <{_from_email}>"
    msg["To"] = f"{to_name} <{to_email}>"
    msg["X-Mailer"] = "AI Interview Coach Mailer"

    # Attach plain text first, HTML second (RFC 2046 — last part preferred)
    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        if settings.SMTP_USE_TLS:
            ctx = ssl.create_default_context()
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.ehlo()
                server.starttls(context=ctx)
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
        else:
            ctx = ssl.create_default_context()
            with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, context=ctx) as server:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)

        logger.info(f"Email sent: '{subject}' → {to_email}")
        return True

    except smtplib.SMTPAuthenticationError as exc:
        logger.error(f"SMTP auth failed for {settings.SMTP_USER}: {exc}")
    except smtplib.SMTPRecipientsRefused as exc:
        logger.error(f"Recipient refused {to_email}: {exc}")
    except Exception as exc:
        logger.error(f"Email send error to {to_email}: {exc}")

    return False
