import smtplib
import ssl
from email.message import EmailMessage

from flask import current_app


def send_otp_email(email: str, otp_code: str, expiry_seconds: int = 300):
    """Send an OTP using the application's configured SMTP server."""
    config = current_app.config
    username = config.get("MAIL_USERNAME")
    password = config.get("MAIL_PASSWORD")
    sender = config.get("MAIL_DEFAULT_SENDER") or username
    if not username or not password or not sender:
        raise RuntimeError("SMTP email credentials or sender are not configured")

    expiry_minutes = max(1, (expiry_seconds + 59) // 60)
    message = EmailMessage()
    message["Subject"] = "GK Construction CRM - OTP Verification"
    message["From"] = sender
    message["To"] = email
    message.set_content(
        f"Your GK Construction CRM verification code is: {otp_code}\n\n"
        f"This code expires in {expiry_minutes} minutes."
    )

    with smtplib.SMTP(
        config["MAIL_SERVER"], config["MAIL_PORT"], timeout=15
    ) as smtp:
        if config.get("MAIL_USE_TLS", True):
            smtp.starttls(context=ssl.create_default_context())
        smtp.login(username, password)
        smtp.send_message(message)