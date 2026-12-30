import datetime

from app import db


class LabourAttendance(db.Model):
    """Labour attendance model - tracks individual labourer attendance."""
    
    __tablename__ = "labour_attendances"
    
    id = db.Column(db.Integer, primary_key=True)
    labour_id = db.Column(
        db.Integer, db.ForeignKey("labours.id"), nullable=False, index=True
    )
    attendance_type = db.Column(
        db.String(20), nullable=False
    )  # "present", "absent"
    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=True, index=True
    )
    notes = db.Column(db.Text, nullable=True)
    status_corrected = db.Column(db.Boolean, default=False, nullable=False)
    corrected_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    corrected_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    labour = db.relationship("Labour", back_populates="attendances")
    site = db.relationship("Site", back_populates="labour_attendances")
    corrector = db.relationship("User", foreign_keys=[corrected_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "attendance_type IN ('present', 'absent')",
            name="valid_labour_attendance_type",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize labour attendance."""
        super(LabourAttendance, self).__init__(**kwargs)
    
    def to_dict(self):
        """Convert labour attendance to dictionary."""
        return {
            "id": self.id,
            "labour_id": self.labour_id,
            "attendance_type": self.attendance_type,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "site_id": self.site_id,
            "notes": self.notes,
            "status_corrected": self.status_corrected,
            "corrected_at": self.corrected_at.isoformat() if self.corrected_at else None,
        }