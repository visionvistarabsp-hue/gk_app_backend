import datetime

from app import db


class UserSiteAssignment(db.Model):
    """User-Site assignment model - many-to-many between users and sites."""
    
    __tablename__ = "user_site_assignments"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=False, index=True
    )
    role_at_site = db.Column(db.String(50), nullable=True)  # e.g., "supervisor", "accountant", "manager", "employee"
    is_primary = db.Column(db.Boolean, default=False, nullable=False)
    assigned_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    expires_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    user = db.relationship("User", back_populates="site_assignments")
    site = db.relationship("Site", back_populates="user_assignments")
    
    def __init__(self, **kwargs):
        """Initialize assignment."""
        super(UserSiteAssignment, self).__init__(**kwargs)
        if not self.is_primary:
            self.is_primary = False
        if not self.expires_at:
            # Set expiry to 1 year from assignment by default
            from datetime import timedelta
            self.expires_at = datetime.datetime.now(datetime.timezone.utc) + timedelta(days=365)
    
    @property
    def is_expired(self):
        """Check if assignment has expired."""
        if self.expires_at is None:
            return False
        return datetime.datetime.now(datetime.timezone.utc) > self.expires_at
    
    def to_dict(self):
        """Convert assignment to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "site_id": self.site_id,
            "role_at_site": self.role_at_site,
            "is_primary": self.is_primary,
            "assigned_at": self.assigned_at.isoformat() if self.assigned_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_expired": self.is_expired,
        }