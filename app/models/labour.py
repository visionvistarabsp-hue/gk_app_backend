import datetime
import math

from app import db


class Labour(db.Model):
    """Labour model - represents workers/laborers."""
    
    __tablename__ = "labours"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False, index=True
    )
    category = db.Column(db.String(50), nullable=True)  # e.g., "general", "mason", "carpenter", "electrician"
    hire_date = db.Column(db.Date, nullable=True)
    status = db.Column(
        db.String(20), nullable=False, default="active"
    )  # "active", "inactive", "on_leave"
    notes = db.Column(db.Text, nullable=True)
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
    user = db.relationship("User", back_populates="labours")
    attendances = db.relationship("LabourAttendance", back_populates="labour")
    salary_calculations = db.relationship("SalaryPayment", back_populates="labour")
    
    def __init__(self, **kwargs):
        """Initialize labour."""
        super(Labour, self).__init__(**kwargs)
        if not self.status:
            self.status = "active"
    
    def to_dict(self):
        """Convert labour to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category": self.category,
            "hire_date": self.hire_date.isoformat() if self.hire_date else None,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }