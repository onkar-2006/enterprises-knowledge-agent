from langchain_core.tools import tool
from typing import List
import smtplib
from email.message import EmailMessage
from ..config import settings
from ...logger import setup_logger

log = setup_logger(__name__)


# --- Tool Implementation (SMTP Logic) ---

def _send_email(recipient: str, subject: str, body: str) -> bool:
    """
    Internal function to handle the secure SMTP connection and email dispatch.
    NOTE: For enterprise use, this should ideally route through a secure internal
    service that handles authentication, not direct credentials.
    """
    try:
        # Get sensitive SMTP settings from the configuration
        smtp_server = settings.smtp.server.get_secret_value()
        smtp_port = settings.smtp.port
        smtp_username = settings.smtp.username
        smtp_password = settings.smtp.password.get_secret_value()
        sender_email = settings.smtp.sender_email

        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient

        # Use SMTP_SSL for secure connection
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(smtp_username, smtp_password)
            server.send_message(msg)

        log.info(f"Email sent successfully to {recipient} with subject: {subject[:30]}...")
        return True

    except Exception as e:
        log.error(f"Failed to send email to {recipient}: {e}")
        return False


# --- LangChain Tool Definition (What the LLM Sees) ---

@tool
def send_email_notification(recipient_email: str, subject: str, body_content: str) -> str:
    """
    Sends a simple, transactional email notification to a specific individual.
    Use this tool for internal communications like policy notifications,
    follow-ups, or status confirmations.

    Args:
        recipient_email: The full email address of the recipient (e.g., jane.doe@corp.com).
        subject: The concise subject line of the email.
        body_content: The full content of the email message.
    """
    if not recipient_email or not subject or not body_content:
        return "Error: Recipient, subject, and body_content are required for sending an email."

    success = _send_email(recipient_email, subject, body_content)

    if success:
        return f"Email successfully queued for delivery to {recipient_email}. Subject: {subject}"
    else:
        return f"Failed to send email to {recipient_email}. Check logs for error details."


# List of new email tools
email_tools = [send_email_notification]

