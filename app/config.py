import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get("SECRET_KEY") or "2263e215ae3cd11d8772f7a9b05c04f51cd380e6c913c06bfb22e4b8828e4961"
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY") or "ff426961d65cccec84447f57af2f3999fbee1f55034d419c04c94ad6fed680b9"
    FLASK_ENV = os.environ.get("FLASK_ENV", "development")
    DEBUG = os.environ.get("DEBUG", "False").lower() == "true"
    TESTING = os.environ.get("TESTING", "False").lower() == "true"
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # OTP Configuration
    OTP_EXPIRY = int(os.environ.get("OTP_EXPIRY", "300"))  # 5 minutes in seconds
    OTP_MAX_RESEND = int(os.environ.get("OTP_MAX_RESEND", "5"))  # Maximum OTP resend attempts
    OTP_RATE_LIMIT_WINDOW = int(os.environ.get("OTP_RATE_LIMIT_WINDOW", "300"))  # Rate limit window in seconds
    
    # Flask-Mail (Gmail SMTP)
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", "587"))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "True").lower() == "true"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "snverse27@gmail.com")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "djsm menoso fixetfkm")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "snverse27@gmail.com")
    
    # Cloudflare R2 (Object Storage)
    R2_ACCOUNT_ID = os.environ.get("R2_ACCOUNT_ID", "f932b757a8dff6374ec673eb531faf53")
    R2_ACCESS_KEY_ID = os.environ.get("R2_ACCESS_KEY_ID", "6d0b478b6f2eb6971206564687826ffb")
    R2_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY", "a61acaf2f1b26d00d48205ad45aaabc2802ed5be95d01015a32370dce96a65c4")
    R2_BUCKET_NAME = os.environ.get("R2_BUCKET_NAME", "gkcrm")
    R2_PUBLIC_URL = os.environ.get("R2_PUBLIC_URL", "https://pub-76c347766d684c02ac456cfa516304fd.r2.dev")
    
    # Redis (for OTP caching, rate limiting, sessions)
    REDIS_URL = os.environ.get("REDIS_URL", "redis://default:gQAAAAAAASJ3AAIgcDIwMzMwZjcxYTFhNzA0ZTdiYWU1NzA2ZDlkZjJjMTA4ZA@enhanced-muskox-74359.upstash.io:6379")
    
    # Application Settings
    SITE_GEOFENCE_RADIUS = int(os.environ.get("SITE_GEOFENCE_RADIUS", "100"))  # Default attendance radius in meters
    COMPANY_NAME = os.environ.get("COMPANY_NAME", "GK Construction")
    SUPPORT_EMAIL = os.environ.get("SUPPORT_EMAIL", "snverse27@gmail.com")
    
    # Frontend URL (for API CORS and redirects)
    FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:8081")  # Expo development server
    CORS_ALLOWED_ORIGINS = os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:8081,http://127.0.0.1:8081").split(",")
    
    # Security
    REMEMBER_COOKIE_DURATION = timedelta(days=30)
    PERMANENT_SESSION_LIFETIME = timedelta(days=30)
    
    # Make app instance accessible
    APP_NAME = "GK Construction CRM"


class ProductionConfig(Config):
    """Production configuration."""
    FLASK_ENV = "production"
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    """Development configuration."""
    FLASK_ENV = "development"
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration."""
    FLASK_ENV = "testing"
    DEBUG = True
    TESTING = True


# Config mapping
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}