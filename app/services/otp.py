import pyotp
import time
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def generate_otp(otp_secret: str, duration: int = 300) -> str:
    """
    Generate a TOTP (Time-based One-Time Password).
    
    Args:
        otp_secret: Base32-encoded secret key
        duration: OTP validity period in seconds (default: 300 = 5 minutes)
    
    Returns:
        OTP code as string
    """
    try:
        # Create TOTP with custom duration
        totp = pyotp.TOTP(otp_secret, interval=duration)
        otp_code = totp.now()
        logger.debug(f"Generated OTP: {otp_code} for secret ending in ...{otp_secret[-6:]}")
        return otp_code
    except Exception as e:
        logger.error(f"OTP generation error: {e}")
        raise


def verify_otp_service(otp_code: str, otp_secret: str, current_time: datetime = None) -> bool:
    """
    Verify a TOTP code against a secret.
    
    Args:
        otp_code: The OTP code to verify
        otp_secret: The base32-encoded secret key
        current_time: Current time for verification (defaults to now)
    
    Returns:
        True if OTP is valid, False otherwise
    """
    try:
        totp = pyotp.TOTP(otp_secret, interval=300)  # 5 minutes
        # Allow for current time drift - verify with current time
        is_valid = totp.verify(otp_code, valid_window=1)
        logger.debug(f"OTP verification: code={otp_code}, valid={is_valid}")
        return is_valid
    except Exception as e:
        logger.error(f"OTP verification error: {e}")
        return False


def check_otp_rate_limit(user_id: int, redis_client, window_seconds: int = 300, max_attempts: int = 5) -> bool:
    """
    Check if user has exceeded OTP rate limit.
    
    Args:
        user_id: User identifier
        redis_client: Redis client instance
        window_seconds: Rate limit window in seconds
        max_attempts: Maximum allowed attempts
    
    Returns:
        True if within limits, False if exceeded
    """
    try:
        key = f"otp_rate_limit:{user_id}"
        current_count = redis_client.get(key)
        
        if current_count is None:
            # First attempt - set with expiry
            redis_client.setex(key, window_seconds, 1)
            return True
        
        count = int(current_count)
        if count >= max_attempts:
            logger.warning(f"OTP rate limit exceeded for user {user_id}: {count} attempts")
            return False
        
        # Increment counter
        redis_client.incr(key)
        return True
    except Exception as e:
        logger.error(f"Rate limit check error: {e}")
        return True  # Allow on error


def reset_otp_rate_limit(user_id: int, redis_client) -> None:
    """Reset OTP rate limit counter for user."""
    try:
        key = f"otp_rate_limit:{user_id}"
        redis_client.delete(key)
    except Exception as e:
        logger.error(f"Rate limit reset error: {e}")