import datetime

from app import db


class Task(db.Model):
    """Task model - represents work tasks assigned to users."""
    
    __tablename__ = "tasks"
    
    id = db.Column(db.Integer, primary_key=True)
    task_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    assigned_to = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=True, index=True
    )
    priority = db.Column(
        db.String(20), nullable=False, default="medium"
    )  # "low", "medium", "high", "urgent"
    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )  # "pending", "in_progress", "completed", "rejected"
    start_date = db.Column(db.Date, nullable=True)
    due_date = db.Column(db.Date, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    category = db.Column(db.String(50), nullable=True)  # e.g., "construction", "maintenance", "admin"
    estimated_hours = db.Column(db.Numeric(6, 2), nullable=True)  # Decimal hours
    actual_hours = db.Column(db.Numeric(6, 2), nullable=True)  # Decimal hours
    attachments = db.Column(db.Text, nullable=True)  # JSON array of attachment paths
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
    assignee = db.relationship("User", foreign_keys=[assigned_to], back_populates="assigned_tasks")
    site = db.relationship("Site", back_populates="tasks")
    creator = db.relationship("User", foreign_keys=[created_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "priority IN ('low', 'medium', 'high', 'urgent')",
            name="valid_task_priority",
        ),
        db.CheckConstraint(
            "status IN ('pending', 'in_progress', 'completed', 'rejected')",
            name="valid_task_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize task."""
        super(Task, self).__init__(**kwargs)
        if not self.task_number:
            self.task_number = self.generate_number()
        if not self.status:
            self.status = "pending"
    
    @staticmethod
    def generate_number():
        """Generate a unique task number."""
        from datetime import datetime
        prefix = "TSK"
        date_part = datetime.now().strftime("%y%m%d")
        last = Task.query.order_by(Task.id.desc()).first()
        if last and last.task_number:
            try:
                last_num = int(last.task_number[3:])
                new_num = last_num + 1
            except ValueError:
                new_num = 1
        else:
            new_num = 1
        return f"{prefix}{date_part}{new_num:04d}"
    
    @property
    def is_pending(self):
        """Check if task is pending."""
        return self.status == "pending"
    
    @property
    def is_in_progress(self):
        """Check if task is in progress."""
        return self.status == "in_progress"
    
    @property
    def is_completed(self):
        """Check if task is completed."""
        return self.status == "completed"
    
    @property
    def is_overdue(self):
        """Check if task is overdue."""
        from datetime import date
        if self.due_date and self.status != "completed":
            return self.due_date < date.today()
        return False
    
    @property
    def hours_ratio(self):
        """Calculate actual vs estimated hours ratio."""
        from decimal import Decimal
        if self.estimated_hours and self.estimated_hours != 0:
            return float(self.actual_hours / self.estimated_hours) if self.actual_hours else 0
        return 0
    
    def to_dict(self):
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "task_number": self.task_number,
            "title": self.title,
            "description": self.description,
            "assigned_to": self.assigned_to,
            "site_id": self.site_id,
            "priority": self.priority,
            "status": self.status,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_by": self.created_by,
            "category": self.category,
            "estimated_hours": float(self.estimated_hours) if self.estimated_hours else None,
            "actual_hours": float(self.actual_hours) if self.actual_hours else None,
            "hours_ratio": self.hours_ratio,
            "attachments": self.attachments,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }