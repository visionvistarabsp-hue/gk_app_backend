import datetime
import json

from app import db


class Challan(db.Model):
    """Challan model - represents material challans (incoming/outgoing)."""
    
    __tablename__ = "challans"
    
    id = db.Column(db.Integer, primary_key=True)
    challan_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=False, index=True
    )
    created_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    items = db.Column(db.Text, nullable=True)  # JSON array of item details
    total_quantity = db.Column(db.Numeric(10, 2), nullable=True)  # Decimal total
    total_weight = db.Column(db.Numeric(10, 2), nullable=True)  # Decimal total weight
    status = db.Column(
        db.String(20), nullable=False, default="draft"
    )  # "draft", "submitted", "accepted", "rejected"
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
    pdf_path = db.Column(db.String(255), nullable=True)  # Path to generated PDF
    
    # Relationships
    creator = db.relationship("User", back_populates="challans")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('draft', 'submitted', 'accepted', 'rejected')",
            name="valid_challan_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize challan."""
        super(Challan, self).__init__(**kwargs)
        if not self.challan_number:
            self.challan_number = self.generate_number()
        if not self.status:
            self.status = "draft"
    
    @staticmethod
    def generate_number():
        """Generate a unique challan number."""
        from datetime import datetime
        prefix = "CH"
        date_part = datetime.now().strftime("%y%m%d")
        last = Challan.query.order_by(Challan.id.desc()).first()
        if last and last.challan_number:
            try:
                last_num = int(last.challan_number[2:])
                new_num = last_num + 1
            except ValueError:
                new_num = 1
        else:
            new_num = 1
        return f"{prefix}{date_part}{new_num:04d}"
    
    @property
    def is_draft(self):
        """Check if challan is draft."""
        return self.status == "draft"
    
    @property
    def is_submitted(self):
        """Check if challan is submitted."""
        return self.status == "submitted"
    
    @property
    def is_accepted(self):
        """Check if challan is accepted."""
        return self.status == "accepted"
    
    @property
    def is_rejected(self):
        """Check if challan is rejected."""
        return self.status == "rejected"
    
    @property
    def items_list(self):
        """Get parsed items list."""
        if self.items:
            try:
                return json.loads(self.items) if isinstance(self.items, str) else self.items
            except (json.JSONDecodeError, TypeError):
                return []
        return []
    
    def to_dict(self):
        """Convert challan to dictionary."""
        return {
            "id": self.id,
            "challan_number": self.challan_number,
            "site_id": self.site_id,
            "created_by": self.created_by,
            "status": self.status,
            "total_quantity": float(self.total_quantity) if self.total_quantity else 0,
            "total_weight": float(self.total_weight) if self.total_weight else 0,
            "item_count": len(self.items_list),
            "pdf_path": self.pdf_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }