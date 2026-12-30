import datetime

from app import db


class AuditLog(db.Model):
    """Audit log model - tracks all important changes for security and compliance."""
    
    __tablename__ = "audit_logs"
    
    id = db.Column(db.Integer, primary_key=True)
    entity_type = db.Column(db.String(50), nullable=False)  # e.g., "user", "site", "labour", "voucher"
    entity_id = db.Column(db.Integer, nullable=False, index=True)  # ID of changed entity
    action = db.Column(
        db.String(20), nullable=False
    )  # "create", "update", "delete"
    old_values = db.Column(db.Text, nullable=True)  # JSON of previous values
    new_values = db.Column(db.Text, nullable=True)  # JSON of new values
    changed_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True, index=True
    )
    changed_at = db.Column(
        db.DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )
    ip_address = db.Column(db.String(45), nullable=True)  # IPv4 or IPv6
    user_agent = db.Column(db.String(500), nullable=True)
    
    # Relationships
    changer = db.relationship("User", foreign_keys=[changed_by])
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint(
            "action IN ('create', 'update', 'delete')",
            name="valid_audit_action",
        ),
    )
    
    def __init__(self, **kwargs):
        """Initialize audit log."""
        super(AuditLog, self).__init__(**kwargs)
    
    @staticmethod
    def log_change(entity_type, entity_id, action, old_values=None, new_values=None, 
                   changed_by=None, ip_address=None, user_agent=None):
        """Create an audit log entry."""
        from . import db as app_db
        
        log_entry = AuditLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None,
            changed_by=changed_by,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        app_db.session.add(log_entry)
        app_db.session.commit()
        return log_entry
    
    def to_dict(self):
        """Convert audit log to dictionary."""
        return {
            "id": self.id,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "action": self.action,
            "old_values": self.old_values,
            "new_values": self.new_values,
            "changed_by": self.changed_by,
            "changed_at": self.changed_at.isoformat() if self.changed_at else None,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
        }