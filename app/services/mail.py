import logging
from flask import current_app

logger = logging.getLogger(__name__)


def send_otp_email(email: str, otp_code: str, expiry_seconds: int = 300):
    """
    Send OTP via email.
    
    In production, this would use Flask-Mail or an email service API.
    For development, this logs the OTP and can be configured to send actually.
    
    Args:
        email: Recipient email address
        otp_code: The OTP code to send
        expiry_seconds: OTP expiry time in seconds
    """
    try:
        expiry_minutes = expiry_seconds / 60
        logger.info(f"OTP EMAIL: To={email}, Code={otp_code}, Expires in {expiry_minutes:.0f} minutes")
        
        # In production, uncomment and configure Flask-Mail:
        # from flask import current_app
        # from extensions import mail
        # mail.send(Message(
        #     subject="GK Construction CRM - OTP Verification",
        #     recipients=[email],
        #     body=f"Your OTP code is: {otp_code}\n\nThis code will expire in {expiry_minutes} minutes.",
        # ))
        
        # For now, just log - in development we can use a tool like MailHog
        current_app.logger.info(f"OTP ready for {email}: {otp_code}")
        
    except Exception as e:
        logger.error(f"Email sending error: {e}")
        raise