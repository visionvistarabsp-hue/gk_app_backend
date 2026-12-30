import datetime

from app import db


class Payment(db.Model):
    """Payment model - represents general payments."""
    
    __tablename__ = "payments"
    
    id = db.Column(db.Integer, primary_key=True)
    payer_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    payee_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True, index=True
    )
    amount = db.Column(db.Numeric(12, 2), nullable=False)  # Decimal amount
    payment_date = db.Column(db.Date, nullable=False)
    payment_method = db.Column(
        db.String(50), nullable=True
    )  # "cash", "bank_transfer", "check", "mobile", etc.
    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )  # "pending", "completed", "failed", "refunded"
    transaction_reference = db.Column(db.String(100), nullable=True)  # External reference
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
    payer = db.relationship("User", foreign_keys=[payer_id], back_populates="payments_made")
    payee = db.relationship("User", foreign_keys=[payee_id], back_populates="payments_received")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "amount > 0",
            name="positive_amount",
        ),
        db.CheckConstraint(
            "status IN ('pending', 'completed', 'failed', 'refunded')",
            name="valid_payment_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize payment."""
        super(Payment, self).__init__(**kwargs)
        if not self.status:
            self.status = "pending"
    
    @property
    def is_completed(self):
        """Check if payment is completed."""
        return self.status == "completed"
    
    @property
    def is_pending(self):
        """Check if payment is pending."""
        return self.status == "pending"
    
    def to_dict(self):
        """Convert payment to dictionary."""
        return {
            "id": self.id,
            "payer_id": self.payer_id,
            "payee_id": self.payee_id,
            "amount": float(self.amount) if self.amount else None,
            "payment_date": self.payment_date.isoformat() if self.payment_date else None,
            "payment_method": self.payment_method,
            "status": self.status,
            "transaction_reference": self.transaction_reference,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }