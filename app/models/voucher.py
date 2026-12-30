import datetime
import json

from app import db


class Voucher(db.Model):
    """Voucher model - represents financial vouchers (material, travel, expense)."""
    
    __tablename__ = "vouchers"
    
    id = db.Column(db.Integer, primary_key=True)
    voucher_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    voucher_type = db.Column(
        db.String(30), nullable=False
    )  # "material", "travel", "expense", "salary"
    reference_id = db.Column(
        db.Integer, nullable=True
    )  # ID of related record (labour_id, site_id, etc.)
    reference_type = db.Column(
        db.String(30), nullable=True
    )  # "labour", "site", "expense", etc.
    amount = db.Column(db.Numeric(12, 2), nullable=False)  # Decimal amount
    issue_date = db.Column(db.Date, nullable=False)
    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )  # "pending", "approved", "rejected"
    generated_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    approved_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    approved_at = db.Column(db.DateTime, nullable=True)
    pdf_path = db.Column(db.String(255), nullable=True)  # Path to generated PDF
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
    generator = db.relationship("User", foreign_keys=[generated_by], back_populates="generated_vouchers")
    approver = db.relationship("User", foreign_keys=[approved_by], back_populates="approved_vouchers")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "voucher_type IN ('material', 'travel', 'expense', 'salary')",
            name="valid_voucher_type",
        ),
        db.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="valid_voucher_status",
        ),
        db.CheckConstraint(
            "amount > 0",
            name="positive_amount",
        ),
    )
    
    # Auto-generate voucher number on create
    @staticmethod
    def generate_number():
        """Generate a unique voucher number."""
        import string
        from datetime import datetime
        prefix = "VC"
        date_part = datetime.now().strftime("%y%m%d")
        # Get last voucher number and increment
        last = Voucher.query.order_by(Voucher.id.desc()).first()
        if last and last.voucher_number:
            try:
                last_num = int(last.voucher_number[2:])
                new_num = last_num + 1
            except ValueError:
                new_num = 1
        else:
            new_num = 1
        return f"{prefix}{date_part}{new_num:04d}"
    
    def __init__(self, **kwargs):
        """Initialize voucher."""
        super(Voucher, self).__init__(**kwargs)
        if not self.voucher_number:
            self.voucher_number = self.generate_number()
        if not self.status:
            self.status = "pending"
    
    @property
    def is_approved(self):
        """Check if voucher is approved."""
        return self.status == "approved"
    
    @property
    def is_pending(self):
        """Check if voucher is pending."""
        return self.status == "pending"
    
    def to_dict(self):
        """Convert voucher to dictionary."""
        return {
            "id": self.id,
            "voucher_number": self.voucher_number,
            "voucher_type": self.voucher_type,
            "reference_id": self.reference_id,
            "reference_type": self.reference_type,
            "amount": float(self.amount) if self.amount else None,
            "issue_date": self.issue_date.isoformat() if self.issue_date else None,
            "status": self.status,
            "generated_by": self.generated_by,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "pdf_path": self.pdf_path,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }