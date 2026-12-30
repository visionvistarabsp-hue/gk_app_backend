import datetime

from app import db


class Notification(db.Model):
    """Notification model - represents in-app notifications."""
    
    __tablename__ = "notifications"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(
        db.String(30), nullable=False
    )  # "attendance", "expense", "approval", "leave", "attendance_reminder", "salary_reminder"
    related_entity_type = db.Column(
        db.String(30), nullable=True
    )  # e.g., "attendance", "expense", "leave", "task", "dpr", "challan"
    related_entity_id = db.Column(db.Integer, nullable=True)  # ID of related record
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    read_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    
    # Relationships
    user = db.relationship("User", back_populates="notifications")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "type IN ('attendance', 'expense', 'approval', 'leave', 'attendance_reminder', 'salary_reminder')",
            name="valid_notification_type",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize notification."""
        super(Notification, self).__init__(**kwargs)
        if not self.is_read:
            self.is_read = False
    
    @property
    def is_unread(self):
        """Check if notification is unread."""
        return not self.is_read
    
    @property
    def is_read_status(self):
        """Check read status."""
        return self.is_read
    
    def mark_as_read(self):
        """Mark notification as read."""
        from datetime import datetime
        self.is_read = True
        self.read_at = datetime.now(datetime.timezone.utc)
        db.session.commit()
    
    def to_dict(self):
        """Convert notification to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "message": self.message,
            "type": self.type,
            "related_entity_type": self.related_entity_type,
            "related_entity_id": self.related_entity_id,
            "is_read": self.is_read,
            "read_at": self.read_at.isoformat() if self.read_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }