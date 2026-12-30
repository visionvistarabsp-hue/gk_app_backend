import datetime

from app import db


class SalaryPayment(db.Model):
    """Salary payment model - tracks salary payments to labourers."""
    
    __tablename__ = "salary_payments"
    
    id = db.Column(db.Integer, primary_key=True)
    labour_id = db.Column(
        db.Integer, db.ForeignKey("labours.id"), nullable=False, index=True
    )
    payment_date = db.Column(db.Date, nullable=False)
    basic_salary = db.Column(db.Numeric(10, 2), nullable=False)  # Decimal basic salary
    deductions = db.Column(db.Numeric(10, 2), nullable=True, default=0)  # Decimal deductions
    net_amount = db.Column(db.Numeric(10, 2), nullable=False)  # Decimal net amount
    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )  # "pending", "paid", "failed"
    payment_method = db.Column(
        db.String(50), nullable=True
    )  # "cash", "bank_transfer", "check"
    transaction_id = db.Column(db.String(100), nullable=True)  # External payment reference
    generated_from = db.Column(
        db.String(50), nullable=True
    )  # "salary_generation", "manual", etc.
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
    labour = db.relationship("Labour", back_populates="salary_payments")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "basic_salary >= 0",
            name="non_negative_basic_salary",
        ),
        db.CheckConstraint(
            "net_amount >= 0",
            name="non_negative_net_amount",
        ),
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'failed')",
            name="valid_payment_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize salary payment."""
        super(SalaryPayment, self).__init__(**kwargs)
        if not self.status:
            self.status = "pending"
    
    @property
    def is_overdue(self):
        """Check if payment is overdue (past payment date and still pending)."""
        from datetime import date
        if self.status != "pending":
            return False
        return self.payment_date < date.today()
    
    def compute_net_amount(self):
        """Compute net amount from basic salary and deductions."""
        from decimal import Decimal
        if self.basic_salary and self.deductions:
            self.net_amount = self.basic_salary - self.deductions
        db.session.commit()
    
    def to_dict(self):
        """Convert salary payment to dictionary."""
        return {
            "id": self.id,
            "labour_id": self.labour_id,
            "payment_date": self.payment_date.isoformat() if self.payment_date else None,
            "basic_salary": float(self.basic_salary) if self.basic_salary else None,
            "deductions": float(self.deductions) if self.deductions else 0,
            "net_amount": float(self.net_amount) if self.net_amount else None,
            "status": self.status,
            "payment_method": self.payment_method,
            "transaction_id": self.transaction_id,
            "generated_from": self.generated_from,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }