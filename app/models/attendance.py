import datetime
import math

from app import db


class Attendance(db.Model):
    """Attendance model - tracks employee/site attendance with geofencing."""
    
    __tablename__ = "attendances"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=True, index=True
    )
    attendance_type = db.Column(
        db.String(30), nullable=False
    )  # "office", "site", "supervisor", "accountant", "manager"
    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    accuracy = db.Column(db.Float, nullable=True)  # GPS accuracy in meters
    method = db.Column(
        db.String(20), nullable=False, default="gps"
    )  # "gps", "beacon", "manual"
    status = db.Column(
        db.String(20), nullable=False
    )  # "present", "absent", "late", "left"
    ip_address = db.Column(db.String(45), nullable=True)  # IPv4 or IPv6
    user_agent = db.Column(db.String(500), nullable=True)
    
    # Relationships
    user = db.relationship("User", back_populates="attendances")
    site_rel = db.relationship("Site", back_populates="attendances")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "attendance_type IN ('office', 'site', 'supervisor', 'accountant', 'manager')",
            name="valid_attendance_type",
        ),
        db.CheckConstraint(
            "status IN ('present', 'absent', 'late', 'left')",
            name="valid_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize attendance."""
        super(Attendance, self).__init__(**kwargs)
    
    @property
    def is_within_geofence(self):
        """Check if the attendance was recorded within the site's geofence."""
        if not self.site_id or self.latitude is None or self.longitude is None:
            return None
        
        from app.models.site import Site as SiteModel
        
        site = db.session.get(SiteModel, self.site_id)
        if not site:
            return None
        
        if site.latitude is None or site.longitude is None:
            return None
        
        # Calculate distance using Haversine formula
        R = 6371000  # Earth radius in meters
        
        lat1 = math.radians(site.latitude)
        lat2 = math.radians(self.latitude)
        delta_lat = math.radians(self.latitude - site.latitude)
        delta_lon = math.radians(self.longitude - site.longitude)
        
        a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        
        distance = R * c
        
        return distance <= site.geofence_radius if distance else False
    
    def is_accurate(self) -> bool:
        """Check if GPS accuracy is acceptable."""
        if self.accuracy is None:
            return True  # No accuracy data - assume OK for manual entry
        return self.accuracy <= 50  # 50m threshold
    
    def to_dict(self):
        """Convert attendance to dictionary."""
        from app.models.site import Site as SiteModel
        site_data = None
        if self.site_id:
            site = db.session.get(SiteModel, self.site_id)
            if site:
                site_data = site.to_dict()
        
        return {
            "id": self.id,
            "user_id": self.user_id,
            "site_id": self.site_id,
            "attendance_type": self.attendance_type,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "accuracy": self.accuracy,
            "method": self.method,
            "status": self.status,
            "is_within_geofence": self.is_within_geofence,
            "is_accurate": self.is_accurate(),
            "site": site_data,
        }