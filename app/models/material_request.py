import datetime
import json

from app import db


class MaterialRequest(db.Model):
    """Material request model - represents requests for materials."""
    
    __tablename__ = "material_requests"
    
    id = db.Column(db.Integer, primary_key=True)
    request_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    requested_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=True, index=True
    )
    status = db.Column(
        db.String(20), nullable=False, default="draft"
    )  # "draft", "submitted", "approved", "rejected", "closed"
    item_description = db.Column(db.Text, nullable=True)
    quantity = db.Column(db.Numeric(10, 2), nullable=False)  # Decimal quantity
    unit = db.Column(db.String(20), nullable=True)  # "pieces", "kg", "liters", etc.
    estimated_cost = db.Column(db.Numeric(12, 2), nullable=True)  # Decimal estimated cost
    actual_cost = db.Column(db.Numeric(12, 2), nullable=True)  # Decimal actual cost
    dispatched = db.Column(db.Boolean, default=False, nullable=False)
    received = db.Column(db.Boolean, default=False, nullable=False)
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
    requester = db.relationship("User", back_populates="material_requests")
    site = db.relationship("Site", back_populates="material_requests")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('draft', 'submitted', 'approved', 'rejected', 'closed')",
            name="valid_material_request_status",
        ),
        db.CheckConstraint(
            "quantity > 0",
            name="positive_quantity",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize material request."""
        super(MaterialRequest, self).__init__(**kwargs)
        if not self.request_number:
            self.request_number = self.generate_number()
        if not self.status:
            self.status = "draft"
    
    @staticmethod
    def generate_number():
        """Generate a unique request number."""
        import string
        from datetime import datetime
        prefix = "MR"
        date_part = datetime.now().strftime("%y%m%d")
        # Get last request number and increment
        last = MaterialRequest.query.order_by(MaterialRequest.id.desc()).first()
        if last and last.request_number:
            try:
                last_num = int(last.request_number[2:])
                new_num = last_num + 1
            except ValueError:
                new_num = 1
        else:
            new_num = 1
        return f"{prefix}{date_part}{new_num:04d}"
    
    @property
    def is_submitted(self):
        """Check if request is submitted."""
        return self.status == "submitted"
    
    @property
    def is_approved(self):
        """Check if request is approved."""
        return self.status == "approved"
    
    @property
    def is_draft(self):
        """Check if request is draft."""
        return self.status == "draft"
    
    def to_dict(self):
        """Convert material request to dictionary."""
        return {
            "id": self.id,
            "request_number": self.request_number,
            "requested_by": self.requested_by,
            "site_id": self.site_id,
            "status": self.status,
            "item_description": self.item_description,
            "quantity": float(self.quantity) if self.quantity else None,
            "unit": self.unit,
            "estimated_cost": float(self.estimated_cost) if self.estimated_cost else None,
            "actual_cost": float(self.actual_cost) if self.actual_cost else None,
            "dispatched": self.dispatched,
            "received": self.received,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }