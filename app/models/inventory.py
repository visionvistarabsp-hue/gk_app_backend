import datetime

from app import db


class Inventory(db.Model):
    """Inventory model - represents materials in stock."""
    
    __tablename__ = "inventory"
    
    id = db.Column(db.Integer, primary_key=True)
    material_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=True)  # e.g., "concrete", "steel", "wood", "fixtures"
    unit = db.Column(db.String(20), nullable=True)  # "pieces", "kg", "liters", "m3", etc.
    current_stock = db.Column(db.Numeric(10, 2), nullable=False, default=0)  # Decimal current stock
    minimum_stock = db.Column(db.Numeric(10, 2), nullable=False, default=0)  # Min threshold
    maximum_stock = db.Column(db.Numeric(10, 2), nullable=False, default=0)  # Max threshold
    unit_cost = db.Column(db.Numeric(10, 2), nullable=True)  # Cost per unit
    total_value = db.Column(db.Numeric(12, 2), nullable=True)  # Computed: current_stock * unit_cost
    location = db.Column(db.String(100), nullable=True)  # Storage location
    reorder_point = db.Column(db.Numeric(10, 2), nullable=True)  # Reorder trigger point
    last_restock = db.Column(db.DateTime, nullable=True)  # When last restocked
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
    stock_movements = db.relationship("StockMovement", back_populates="inventory_item")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "current_stock >= 0",
            name="non_negative_stock",
        ),
        db.CheckConstraint(
            "minimum_stock >= 0",
            name="non_negative_minimum",
        ),
        db.CheckConstraint(
            "maximum_stock >= minimum_stock",
            name="valid_max_min_range",
        ),
        db.CheckConstraint(
            "reorder_point >= 0",
            name="non_negative_reorder",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize inventory."""
        super(Inventory, self).__init__(**kwargs)
        if not self.unit_cost:
            self.unit_cost = 0
        if not self.reorder_point:
            self.reorder_point = self.minimum_stock
    
    @property
    def is_low_stock(self):
        """Check if stock is below minimum threshold."""
        return self.current_stock < self.minimum_stock
    
    @property
    def is_over_stock(self):
        """Check if stock exceeds maximum threshold."""
        return self.current_stock > self.maximum_stock
    
    @property
    def computed_total_value(self):
        """Compute total value of current stock."""
        from decimal import Decimal
        if self.current_stock and self.unit_cost:
            return self.current_stock * self.unit_cost
        return Decimal("0.00")
    
    def update_stock(self, quantity_change, movement_type, reference_id=None, notes=None):
        """Update stock level with transaction."""
        from decimal import Decimal
        from app.models.stock_movement import StockMovement
        
        with db.session.no_autoflush:
            self.current_stock += Decimal(str(quantity_change))
            self.updated_at = datetime.datetime.now(datetime.timezone.utc)
            
            # Create stock movement record
            movement = StockMovement(
                inventory_item=self,
                quantity=quantity_change,
                movement_type=movement_type,
                reference_id=reference_id,
                notes=notes,
            )
            db.session.add(movement)
        
        db.session.commit()
        return self.current_stock
    
    def to_dict(self):
        """Convert inventory to dictionary."""
        return {
            "id": self.id,
            "material_name": self.material_name,
            "category": self.category,
            "unit": self.unit,
            "current_stock": float(self.current_stock) if self.current_stock else 0,
            "minimum_stock": float(self.minimum_stock) if self.minimum_stock else 0,
            "maximum_stock": float(self.maximum_stock) if self.maximum_stock else 0,
            "unit_cost": float(self.unit_cost) if self.unit_cost else 0,
            "total_value": float(self.computed_total_value) if self.computed_total_value else 0,
            "location": self.location,
            "reorder_point": float(self.reorder_point) if self.reorder_point else 0,
            "last_restock": self.last_restock.isoformat() if self.last_restock else None,
            "is_low_stock": self.is_low_stock,
            "is_over_stock": self.is_over_stock,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }