import datetime
import json

from app import db


class DPR(db.Model):
    """DPR (Daily Progress Report) model - represents daily site progress reports."""
    
    __tablename__ = "dprs"
    
    id = db.Column(db.Integer, primary_key=True)
    dpr_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    site_id = db.Column(
        db.Integer, db.ForeignKey("sites.id"), nullable=False, index=True
    )
    author_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=True)
    content = db.Column(db.Text, nullable=True)
    status = db.Column(
        db.String(20), nullable=False, default="draft"
    )  # "draft", "submitted", "reviewed", "approved", "rejected"
    submitted_at = db.Column(db.DateTime, nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    reviewed_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )
    pdf_path = db.Column(db.String(255), nullable=True)  # Path to generated PDF
    images_paths = db.Column(db.Text, nullable=True)  # JSON array of image URLs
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
    site = db.relationship("Site", back_populates="dprs")
    author = db.relationship("User", foreign_keys=[author_id])
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('draft', 'submitted', 'reviewed', 'approved', 'rejected')",
            name="valid_dpr_status",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize DPR."""
        super(DPR, self).__init__(**kwargs)
        if not self.dpr_number:
            self.dpr_number = self.generate_number()
        if not self.status:
            self.status = "draft"
    
    @staticmethod
    def generate_number():
        """Generate a unique DPR number."""
        from datetime import datetime
        prefix = "DPR"
        date_part = datetime.now().strftime("%y%m%d")
        last = DPR.query.order_by(DPR.id.desc()).first()
        if last and last.dpr_number:
            try:
                last_num = int(last.dpr_number[3:])
                new_num = last_num + 1
            except ValueError:
                new_num = 1
        else:
            new_num = 1
        return f"{prefix}{date_part}{new_num:04d}"
    
    @property
    def is_draft(self):
        """Check if DPR is draft."""
        return self.status == "draft"
    
    @property
    def is_submitted(self):
        """Check if DPR is submitted."""
        return self.status == "submitted"
    
    @property
    def is_approved(self):
        """Check if DPR is approved."""
        return self.status == "approved"
    
    @property
    def is_rejected(self):
        """Check if DPR is rejected."""
        return self.status == "rejected"
    
    @property
    def has_images(self):
        """Check if DPR has associated images."""
        if self.images_paths:
            try:
                photos = json.loads(self.images_paths) if isinstance(self.images_paths, str) else self.images_paths
                return len(photos) > 0
            except (json.JSONDecodeError, TypeError):
                return False
        return False
    
    def to_dict(self):
        """Convert DPR to dictionary."""
        # Parse images paths if present
        photos = []
        if self.images_paths:
            try:
                photos = json.loads(self.images_paths) if isinstance(self.images_paths, str) else self.images_paths
            except (json.JSONDecodeError, TypeError):
                photos = []
        
        return {
            "id": self.id,
            "dpr_number": self.dpr_number,
            "site_id": self.site_id,
            "author_id": self.author_id,
            "title": self.title,
            "content": self.content,
            "status": self.status,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "reviewed_by": self.reviewed_by,
            "pdf_path": self.pdf_path,
            "image_count": len(photos) if photos else 0,
            "has_images": self.has_images,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }