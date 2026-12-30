import datetime

from app import db


class LeaveApplication(db.Model):
    """Leave application model - represents employee leave requests."""
    
    __tablename__ = "leave_applications"
    
    id = db.Column(db.Integer, primary_key=True)
    leave_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    employee_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    leave_type_id = db.Column(db.Integer, db.ForeignKey("leave_types.id"), nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_days = db.Column(db.Numeric(5, 2), nullable=False)  # Decimal days
    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )  # "pending", "approved", "rejected", "cancelled"
    reason = db.Column(db.Text, nullable=True)
    attachment_paths = db.Column(db.Text, nullable=True)  # JSON array of attachment paths/URLs
    submitted_at = db.Column(db.DateTime, nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    approved_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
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
    employee = db.relationship("User", back_populates="leave_applications")
    leave_type = db.relationship("LeaveType", back_populates="leave_applications", foreign_keys=[leave_type_id])
    approver = db.relationship("User", foreign_keys=[approved_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected', 'cancelled')",
            name="valid_leave_status",
        ),
        db.CheckConstraint(
            "start_date <= end_date",
            name="valid_leave_date_range",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize leave application."""
        super(LeaveApplication, self).__init__(**kwargs)
        if not self.leave_number:
            self.leave_number = self.generate_number()
        if not self.status:
            self.status = "pending"
    
    @staticmethod
    def generate_number():
        """Generate a unique leave number."""
        from datetime import datetime
        prefix = "LV"
        date_part = datetime.now().strftime("%y%m%d")
        last = LeaveApplication.query.order_by(LeaveApplication.id.desc()).first()
        if last and last.leave_number:
            try:
                last_num = int(last.leave_number[2:])
                new_num = last_num + 1
            except ValueError:
                new_num = 1
        else:
            new_num = 1
        return f"{prefix}{date_part}{new_num:04d}"
    
    @property
    def is_pending(self):
        """Check if leave is pending."""
        return self.status == "pending"
    
    @property
    def is_approved(self):
        """Check if leave is approved."""
        return self.status == "approved"
    
    @property
    def is_rejected(self):
        """Check if leave is rejected."""
        return self.status == "rejected"
    
    @property
    def is_cancelled(self):
        """Check if leave is cancelled."""
        return self.status == "cancelled"
    
    @property
    def date_range(self):
        """Get leave date range string."""
        from datetime import date
        if self.start_date and self.end_date:
            return f"{self.start_date.strftime('%Y-%m-%d')} to {self.end_date.strftime('%Y-%m-%d')}"
        return "N/A"
    
    def to_dict(self):
        """Convert leave application to dictionary."""
        # Parse attachment paths if present
        attachments = []
        if self.attachment_paths:
            try:
                attachments = json.loads(self.attachment_paths) if isinstance(self.attachment_paths, str) else self.attachment_paths
            except (json.JSONDecodeError, TypeError):
                attachments = []
        
        return {
            "id": self.id,
            "leave_number": self.leave_number,
            "employee_id": self.employee_id,
            "leave_type_id": self.leave_type_id,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "total_days": float(self.total_days) if self.total_days else 0,
            "status": self.status,
            "reason": self.reason,
            "attachment_count": len(attachments),
            "attachment_paths": attachments,
            "date_range": self.date_range,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "approved_by": self.approved_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }