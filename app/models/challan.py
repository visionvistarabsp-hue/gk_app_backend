import datetime
import math
import hashlib
from app import db
from app.models import Site, User


class Challan(db.Model):
    """Challan model - tracks incoming/outgoing material challans."""
    
    __tablename__ = "challans"
    
    id = db.Column(db.Integer, primary_key=True)
    request_number = db.Column(
        db.String(50), nullable=False, index=True
    )  # Reference to material request number
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=True, index=True
    )
    challan_number = db.Column(db.String(50), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    party_name = db.Column(db.String(100), nullable=False)
    vehicle_number = db.Column(db.String(20), nullable=True)
    material_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(10), nullable=True)  # e.g., "09:30"
    driver_name = db.Column(db.String(50), nullable=True)
    type = db.Column(
        db.String(20), nullable=False
    )  # "incoming" or "outgoing"
    status = db.Column(
        db.String(20), nullable=False, default="draft"
    )  # "draft", "submitted", "approved"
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
    site_rel = db.relationship("Site", back_populates="challans")
    created_by_user = db.relationship("User", back_populates="created_challans")
    
    def __init__(self, **kwargs):
        """Initialize challan."""
        super(Challan, self).__init__(**kwargs)
        if not self.status:
            self.status = "draft"
    
    def to_dict(self):
        """Convert challan to dictionary."""
        return {
            "id": self.id,
            "request_number": self.request_number,
            "site_id": self.site_id,
            "challan_number": self.challan_number,
            "date": self.date.isoformat() if self.date else None,
            "party_name": self.party_name,
            "vehicle_number": self.vehicle_number,
            "material_name": self.material_name,
            "quantity": self.quantity,
            "unit": self.unit,
            "time": self.time,
            "driver_name": self.driver_name,
            "type": self.type,
            "status": self.status,
        }


class Site(db.Model):
    """Site model - updated relationship to include challans."""
    __tablename__ = "sites"
    
    # ... existing fields ...
    
    # Update relationship to include challans
    challans = db.relationship("Challan", back_populates="site_rel")