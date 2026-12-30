import datetime

from app import db


class StockMovement(db.Model):
    """Stock movement model - tracks all inventory transactions."""
    
    __tablename__ = "stock_movements"
    
    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(
        db.Integer, db.ForeignKey("inventory.id"), nullable=False, index=True
    )
    movement_type = db.Column(
        db.String(30), nullable=False
    )  # "opening", "receipt", "issue", "transfer", "adjustment"
    quantity = db.Column(db.Numeric(10, 2), nullable=False)  # Decimal quantity
    previous_stock = db.Column(db.Numeric(10, 2), nullable=False)  # Stock before movement
    new_stock = db.Column(db.Numeric(10, 2), nullable=False)  # Stock after movement
    reference_type = db.Column(
        db.String(30), nullable=True
    )  # "material_request", "task", "voucher", etc.
    reference_id = db.Column(db.Integer, nullable=True)  # ID of referencing record
    performed_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    performed_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    inventory_item = db.relationship("Inventory", back_populates="stock_movements")
    performer = db.relationship("User", foreign_keys=[performed_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "movement_type IN ('opening', 'receipt', 'issue', 'transfer', 'adjustment')",
            name="valid_movement_type",
        ),
        db.CheckConstraint(
            "quantity != 0",
            name="non_zero_quantity",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize stock movement."""
        super(StockMovement, self).__init__(**kwargs)
    
    @property
    def is_receipt(self):
        """Check if movement is a receipt (incoming)."""
        return self.movement_type == "receipt"
    
    @property
    def is_issue(self):
        """Check if movement is an issue (outgoing)."""
        return self.movement_type == "issue"
    
    @property
    def is_transfer(self):
        """Check if movement is a transfer."""
        return self.movement_type == "transfer"
    
    def to_dict(self):
        """Convert stock movement to dictionary."""
        return {
            "id": self.id,
            "inventory_id": self.inventory_id,
            "movement_type": self.movement_type,
            "quantity": float(self.quantity) if self.quantity else 0,
            "previous_stock": float(self.previous_stock) if self.previous_stock else 0,
            "new_stock": float(self.new_stock) if self.new_stock else 0,
            "reference_type": self.reference_type,
            "reference_id": self.reference_id,
            "performed_by": self.performed_by,
            "performed_at": self.performed_at.isoformat() if self.performed_at else None,
            "notes": self.notes,
        }