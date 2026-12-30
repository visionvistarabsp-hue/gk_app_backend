import datetime

from app import db


class LeaveType(db.Model):
    """Leave type model - represents types of leave."""
    
    __tablename__ = "leave_types"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.String(200), nullable=True)
    is_paid = db.Column(db.Boolean, default=True, nullable=False)
    max_days_per_year = db.Column(db.Numeric(5, 2), nullable=True)  # Maximum days per year
    accrual_rate = db.Column(db.Numeric(5, 2), nullable=True)  # Days accrued per month
    
    # Relationships
    leave_applications = db.relationship("LeaveApplication", back_populates="leave_type")
    
    # Default leave types
    DEFAULT_TYPES = [
        {"name": "annual", "description": "Annual/Paid leave", "is_paid": True, "max_days_per_year": 30},
        {"name": "sick", "description": "Sick leave", "is_paid": True, "max_days_per_year": 15},
        {"name": " maternity", "description": "Maternity leave", "is_paid": True, "max_days_per_year": 90},
        {"name": "paternity", "description": "Paternity leave", "is_paid": True, "max_days_per_year": 15},
        {"name": "casual", "description": "Casual leave", "is_paid": True, "max_days_per_year": 10},
    ]
    
    def __init__(self, **kwargs):
        """Initialize leave type."""
        super(LeaveType, self).__init__(**kwargs)
    
    @classmethod
    def initialize_defaults(cls):
        """Initialize default leave types."""
        for lt_data in cls.DEFAULT_TYPES:
            existing = cls.query.filter_by(name=lt_data["name"]).first()
            if not existing:
                lt = cls(
                    name=lt_data["name"],
                    description=lt_data["description"],
                    is_paid=lt_data["is_paid"],
                    max_days_per_year=lt_data["max_days_per_year"],
                )
                db.session.add(lt)
        db.session.commit()
    
    def to_dict(self):
        """Convert leave type to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_paid": self.is_paid,
            "max_days_per_year": float(self.max_days_per_year) if self.max_days_per_year else None,
            "accrual_rate": float(self.accrual_rate) if self.accrual_rate else None,
        }