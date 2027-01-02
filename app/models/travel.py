import datetime

from app import db


class Travel(db.Model):
    """Travel model - represents employee travel records."""
    
    __tablename__ = "travels"
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    purpose = db.Column(db.String(200), nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    distance_km = db.Column(db.Numeric(8, 2), nullable=True)  # Decimal kilometers
    route_details = db.Column(db.Text, nullable=True)
    status = db.Column(
        db.String(20), nullable=False, default="submitted"
    )  # "submitted", "approved", "rejected"
    submitted_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    approved_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    approved_at = db.Column(db.DateTime, nullable=True)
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
    employee = db.relationship("User", foreign_keys=[employee_id])
    submitter = db.relationship("User", foreign_keys=[submitted_by])
    approver = db.relationship("User", foreign_keys=[approved_by])
    
    # Photos stored as file paths (referencing R2 storage)
    photo_paths = db.Column(db.Text, nullable=True)  # JSON array of photo URLs/paths
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "start_date <= end_date",
            name="valid_date_range",
        ),
        db.CheckConstraint(
            "status IN ('submitted', 'approved', 'rejected')",
            name="valid_travel_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize travel."""
        super(Travel, self).__init__(**kwargs)
        if not self.status:
            self.status = "submitted"
    
    @property
    def is_approved(self):
        """Check if travel is approved."""
        return self.status == "approved"
    
    @property
    def is_pending(self):
        """Check if travel is pending."""
        return self.status == "submitted"
    
    @property
    def duration_days(self):
        """Calculate travel duration in days."""
        from datetime import date
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days + 1
        return 0
    
    def to_dict(self):
        """Convert travel to dictionary."""
        # Parse photo paths if present
        photos = []
        if self.photo_paths:
            try:
                photos = json.loads(self.photo_paths) if isinstance(self.photo_paths, str) else self.photo_paths
            except (json.JSONDecodeError, TypeError):
                photos = []
        
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "purpose": self.purpose,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "distance_km": float(self.distance_km) if self.distance_km else None,
            "route_details": self.route_details,
            "status": self.status,
            "duration_days": self.duration_days,
            "submitted_by": self.submitted_by,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "photo_count": len(photos),
            "photo_paths": photos,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }