from app import db
import json


class CompanySetting(db.Model):
    """Company settings model - stores global configuration."""
    
    __tablename__ = "company_settings"
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False, index=True)
    value = db.Column(db.Text, nullable=True)  # JSON for complex settings
    description = db.Column(db.String(200), nullable=True)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        onupdate=lambda: datetime.datetime.now(datetime.timezone.utc),
    )
    
    # Pre-populated default values
    DEFAULT_VALUES = {
        "geofence_radius": "100",  # Default attendance radius in meters
        "company_name": "GK Construction",
        "support_email": "snverse27@gmail.com",
        "currency": "USD",
        "timezone": "UTC",
    }
    
    @classmethod
    def get_value(cls, key: str, default=None):
        """Get setting value by key."""
        setting = cls.query.filter_by(key=key).first()
        if setting and setting.value:
            try:
                return json.loads(setting.value) if setting.value.startswith("{") else setting.value
            except (json.JSONDecodeError, ValueError):
                return setting.value
        return default
    
    @classmethod
    def set_value(cls, key: str, value, description: str = None):
        """Set setting value."""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            setting.value = json.dumps(value) if not isinstance(value, str) else value
            setting.description = description
        else:
            setting = cls(key=key, value=json.dumps(value) if not isinstance(value, str) else value, description=description)
            db.session.add(setting)
        db.session.commit()
        return setting
    
    @classmethod
    def initialize_defaults(cls):
        """Initialize default settings from configuration."""
        from app.config import Config
        for key, default in cls.DEFAULT_VALUES.items():
            existing = cls.query.filter_by(key=key).first()
            if not existing:
                cls.set_value(key, default)
    
    def __repr__(self):
        return f"<CompanySetting {self.key}>"