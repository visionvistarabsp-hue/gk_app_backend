import datetime

from app import db


class Expense(db.Model):
    """Expense model - represents company expenses."""
    
    __tablename__ = "expenses"
    
    id = db.Column(db.Integer, primary_key=True)
    expense_type = db.Column(
        db.String(30), nullable=False
    )  # "travel", "petrol", "material", "other"
    amount = db.Column(db.Numeric(12, 2), nullable=False)  # Decimal amount
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=True)
    receipt_path = db.Column(db.String(255), nullable=True)  # Path to receipt image
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=True, index=True
    )
    labour_id = db.Column(
        db.Integer, db.ForeignKey("labours.id"), nullable=True, index=True
    )
    submitted_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    approved_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    approved_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )  # "pending", "approved", "rejected"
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
    site = db.relationship("Site", back_populates="expenses")
    labour = db.relationship("Labour", back_populates="expenses")
    submitter = db.relationship("User", foreign_keys=[submitted_by])
    approver = db.relationship("User", foreign_keys=[approved_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "expense_type IN ('travel', 'petrol', 'material', 'other')",
            name="valid_expense_type",
        ),
        db.CheckConstraint(
            "amount > 0",
            name="positive_amount",
        ),
        db.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="valid_expense_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize expense."""
        super(Expense, self).__init__(**kwargs)
        if not self.status:
            self.status = "pending"
    
    @property
    def is_approved(self):
        """Check if expense is approved."""
        return self.status == "approved"
    
    @property
    def is_pending(self):
        """Check if expense is pending."""
        return self.status == "pending"
    
    def to_dict(self):
        """Convert expense to dictionary."""
        return {
            "id": self.id,
            "expense_type": self.expense_type,
            "amount": float(self.amount) if self.amount else None,
            "date": self.date.isoformat() if self.date else None,
            "description": self.description,
            "receipt_path": self.receipt_path,
            "site_id": self.site_id,
            "labour_id": self.labour_id,
            "submitted_by": self.submitted_by,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }