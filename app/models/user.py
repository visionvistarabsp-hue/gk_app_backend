import datetime
import secrets

from passlib.hash import bcrypt as bcrypt_hash

from app import db


class User(db.Model):
    """User model for CRM authentication and authorization."""
    
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    otp_secret = db.Column(db.String(32), nullable=True, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    role = db.Column(db.String(50), nullable=True)  # Populated via role relationship
    last_login = db.Column(db.DateTime, nullable=True)
    login_count = db.Column(db.Integer, default=0, nullable=False)
    
    # OTP tracking
    otp_attempts = db.Column(db.Integer, default=0, nullable=False)
    otp_last_attempt = db.Column(db.DateTime, nullable=True)
    otp_expires_at = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(
        db.DateTime, 
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        onupdate=lambda: datetime.datetime.now(datetime.timezone.utc),
    )
    
    # Relationships
    roles = db.relationship("Role", secondary="user_roles", back_populates="users")
    site_assignments = db.relationship("UserSiteAssignment", back_populates="user")
    labours = db.relationship("Labour", back_populates="user", uselist=False)
    attendances = db.relationship("Attendance", back_populates="user")
    created_sites = db.relationship("Site", back_populates="created_by_user")
    created_dprs = db.relationship("DPR", back_populates="created_by_user")
    created_challans = db.relationship("Challan", back_populates="created_by_user")
    created_tasks = db.relationship("Task", back_populates="created_by_user")
    created_leaves = db.relationship("LeaveApplication", back_populates="employee_user")
    notifications = db.relationship("Notification", back_populates="user")
    uploaded_files = db.relationship("UploadedFile", back_populates="uploader")
    
    def set_password(self, password: str):
        """Hash and set password."""
        self.password_hash = bcrypt_hash.hash(password)
    
    def check_password(self, password: str) -> bool:
        """Verify password against hash."""
        try:
            return bcrypt_hash.verify(password, self.password_hash)
        except Exception:
            return False
    
    def to_dict(self, include_password=False):
        """Convert user to dictionary."""
        data = {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "is_verified": self.is_verified,
            "is_active": self.is_active,
            "role": self.role,
            "login_count": self.login_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_password:
            data["password_hash"] = self.password_hash
        return data
    
    def __repr__(self):
        return f"<User {self.email}>"