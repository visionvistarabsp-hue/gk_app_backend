import datetime

from app import db


class LabourSalaryRateHistory(db.Model):
    """Labour salary rate history model - tracks rate changes over time."""
    
    __tablename__ = "labour_salary_rate_history"
    
    id = db.Column(db.Integer, primary_key=True)
    labour_id = db.Column(
        db.Integer, db.ForeignKey("labours.id"), nullable=False, index=True
    )
    rate = db.Column(db.Numeric(10, 2), nullable=False)  # Decimal salary rate
    effective_from = db.Column(db.Date, nullable=False)
    effective_to = db.Column(db.Date, nullable=True)  # NULL = current rate
    is_current = db.Column(db.Boolean, default=False, nullable=False)
    changed_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    change_reason = db.Column(db.String(100), nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    
    # Relationships
    labour = db.relationship("Labour", back_populates="salary_history")
    changer = db.relationship("User", foreign_keys=[changed_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "rate > 0",
            name="positive_rate",
        ),
        db.CheckConstraint(
            "effective_to IS NULL OR effective_to > effective_from",
            name="valid_date_range",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize salary rate history."""
        super(LabourSalaryRateHistory, self).__init__(**kwargs)
        if not self.is_current and not self.effective_to:
            from datetime import date
            self.effective_to = date.today()
    
    @property
    def is_valid_date(self):
        """Check if the rate is valid for the current date."""
        from datetime import date
        today = date.today()
        effective_from = self.effective_from or today
        effective_to = self.effective_to or today
        return effective_from <= today and (effective_to is None or effective_to >= today)
    
    def to_dict(self):
        """Convert salary rate history to dictionary."""
        return {
            "id": self.id,
            "labour_id": self.labour_id,
            "rate": float(self.rate) if self.rate else None,
            "effective_from": self.effective_from.isoformat() if self.effective_from else None,
            "effective_to": self.effective_to.isoformat() if self.effective_to else None,
            "is_current": self.is_current,
            "change_reason": self.change_reason,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }