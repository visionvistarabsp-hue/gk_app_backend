from unittest.mock import patch

import pytest

from app import create_app
from app.services.mail import send_otp_email


def test_send_otp_email_uses_configured_smtp():
    app = create_app("testing")
    app.config.update(
        MAIL_SERVER="smtp.example.com",
        MAIL_PORT=587,
        MAIL_USE_TLS=True,
        MAIL_USERNAME="sender@example.com",
        MAIL_PASSWORD="test-password",
        MAIL_DEFAULT_SENDER="sender@example.com",
    )

    with app.app_context(), patch("app.services.mail.smtplib.SMTP") as smtp_factory:
        smtp = smtp_factory.return_value.__enter__.return_value

        send_otp_email("recipient@example.com", "123456", 300)

    smtp_factory.assert_called_once_with("smtp.example.com", 587, timeout=15)
    smtp.starttls.assert_called_once()
    smtp.login.assert_called_once_with("sender@example.com", "test-password")
    message = smtp.send_message.call_args.args[0]
    assert message["To"] == "recipient@example.com"
    assert "123456" in message.get_content()
    assert "5 minutes" in message.get_content()


def test_send_otp_email_requires_credentials():
    app = create_app("testing")
    app.config.update(MAIL_USERNAME="", MAIL_PASSWORD="", MAIL_DEFAULT_SENDER="")

    with app.app_context(), pytest.raises(RuntimeError, match="not configured"):
        send_otp_email("recipient@example.com", "123456")
