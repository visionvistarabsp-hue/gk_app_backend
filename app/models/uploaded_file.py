import hashlib
import datetime
import os

from app import db


class UploadedFile(db.Model):
    """Uploaded file model - represents uploaded files with metadata."""
    
    __tablename__ = "uploaded_files"
    
    id = db.Column(db.Integer, primary_key=True)
    file_name = db.Column(db.String(255), nullable=False)  # Stored filename
    original_name = db.Column(db.String(255), nullable=False)  # Original client filename
    file_path = db.Column(db.String(500), nullable=True)  # Path to stored file
    file_size = db.Column(db.Integer, nullable=True)  # Size in bytes
    file_type = db.Column(db.String(100), nullable=True)  # MIME type or extension
    uploader_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True, index=True
    )
    related_entity_type = db.Column(
        db.String(30), nullable=True
    )  # e.g., "dpr", "travel", "voucher", "challan", "material", "employee", "task"
    related_entity_id = db.Column(db.Integer, nullable=True)  # ID of related record
    storage_type = db.Column(
        db.String(20), nullable=False, default="r2"
    )  # "r2", "local"
    checksum = db.Column(db.String(64), nullable=True)  # SHA256 hash
    access_url = db.Column(db.String(500), nullable=True)  # Public/download URL
    expires_at = db.Column(db.DateTime, nullable=True)  # URL expiry
    uploaded_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    
    # Relationships
    uploader = db.relationship("User")
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "storage_type IN ('r2', 'local')",
            name="valid_storage_type",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize uploaded file."""
        super(UploadedFile, self).__init__(**kwargs)
        if not self.checksum and self.file_path and os.path.exists(self.file_path):
            self.checksum = self._compute_checksum()
        if not self.access_url and self.file_path:
            self.access_url = self._generate_access_url()
    
    def _compute_checksum(self):
        """Compute SHA256 checksum of the file."""
        try:
            sha256 = hashlib.sha256()
            with open(self.file_path, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except Exception:
            return None
    
    def _generate_access_url(self):
        """Generate access URL for the file."""
        if self.storage_type == "r2":
            from flask import current_app
            public_url = current_app.config.get("R2_PUBLIC_URL")
            return f"{public_url}/{self.file_name}" if public_url else f"/uploads/{self.file_name}"
        else:
            # Local file URL
            return f"/uploads/{self.file_name}"
    
    @property
    def is_expired(self):
        """Check if file access URL has expired."""
        from datetime import datetime
        if self.expires_at:
            return datetime.now(datetime.timezone.utc) > self.expires_at
        return False
    
    def to_dict(self):
        """Convert uploaded file to dictionary."""
        return {
            "id": self.id,
            "file_name": self.file_name,
            "original_name": self.original_name,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "file_type": self.file_type,
            "uploader_id": self.uploader_id,
            "related_entity_type": self.related_entity_type,
            "related_entity_id": self.related_entity_id,
            "storage_type": self.storage_type,
            "checksum": self.checksum,
            "access_url": self.access_url,
            "is_expired": self.is_expired,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }