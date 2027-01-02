import datetime
import math

from app import db


class Site(db.Model):
    """Site model - represents construction sites/locations."""
    
    __tablename__ = "sites"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    address = db.Column(db.String(200), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    geofence_radius = db.Column(db.Float, default=100.0, nullable=False)  # in meters, default from .env
    is_active = db.Column(db.Boolean, default=True, nullable=False)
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
    # created_by_user will be accessed via relationship, not stored as denormalized column here
    user_assignments = db.relationship("UserSiteAssignment", back_populates="site")
    attendances = db.relationship("Attendance", back_populates="site_rel")
    dprs = db.relationship("DPR", back_populates="site")
    challans = db.relationship("Challan", back_populates="site_rel")
    
    def __init__(self, **kwargs):
        """Initialize site."""
        super(Site, self).__init__(**kwargs)
        if not self.is_active:
            self.is_active = True
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two points using Haversine formula.
        
        Args:
            lat1, lon1: Point 1 coordinates
            lat2, lon2: Point 2 coordinates
        
        Returns:
            Distance in meters
        """
        if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
            return None
        
        R = 6371000  # Earth radius in meters
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def is_within_geofence(self, lat, lon) -> bool:
        """
        Check if a coordinate is within the site's geofence.
        
        Args:
            lat, lon: Coordinate to check
        
        Returns:
            True if within geofence radius
        """
        from app.models import Site as SiteModel
        from app import current_app
        
        if self.latitude is None or self.longitude is None:
            return False
        
        # Use current_app config for geofence radius if not set on site
        radius = self.geofence_radius or current_app.config.get("SITE_GEOFENCE_RADIUS", 100)
        
        site = SiteModel.query.filter_by(id=self.id).first()
        if not site:
            return False
        
        if site.latitude is None or site.longitude is None:
            return False
        
        # Calculate distance
        R = 6371000  # Earth radius in meters
        
        lat1 = math.radians(site.latitude)
        lat2 = math.radians(lat)
        delta_lat = math.radians(lat - site.latitude)
        delta_lon = math.radians(lon - site.longitude)
        
        a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        
        distance = R * c
        
        return distance <= radius
    
    def to_dict(self):
        """Convert site to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "address": self.address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "geofence_radius": self.geofence_radius,
            "is_active": self.is_active,
        }