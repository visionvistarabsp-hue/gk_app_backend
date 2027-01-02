from datetime import datetime
from flask import Blueprint, jsonify, g, request
from flask_jwt_extended import jwt_required
from app import db
from app.models import Notification

bp = Blueprint("notifications", __name__, url_prefix="/api/v1/notifications")


@bp.route("/", methods=["GET"])
@jwt_required()
def list_notifications():
    user_id = getattr(g, "current_user_id", None)
    query = Notification.query.filter_by(user_id=user_id)
    if request.args.get("unread") == "true":
        query = query.filter_by(is_read=False)
    items = query.order_by(Notification.created_at.desc()).all()
    return jsonify({"success": True, "notifications": [item.to_dict() for item in items]})


@bp.route("/<int:notification_id>/read", methods=["POST"])
@jwt_required()
def mark_read(notification_id):
    user_id = getattr(g, "current_user_id", None)
    item = db.session.get(Notification, notification_id)
    if not item or item.user_id != user_id:
        return jsonify({"error": "not_found", "message": "Notification not found"}), 404
    item.is_read = True
    item.read_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"success": True, "notification": item.to_dict()})
