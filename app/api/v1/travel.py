from datetime import date
from flask import Blueprint, jsonify, g, request
from flask_jwt_extended import jwt_required
from app import db
from app.models import Travel

bp = Blueprint("travel", __name__, url_prefix="/api/v1/travel")


@bp.route("/", methods=["GET", "POST"])
@jwt_required()
def travel():
    if request.method == "GET":
        items = Travel.query.order_by(Travel.created_at.desc()).all()
        return jsonify({"success": True, "travel": [item.to_dict() for item in items]})
    data = request.get_json(silent=True) or {}
    try:
        item = Travel(
            employee_id=getattr(g, "current_user_id", None),
            purpose=data.get("purpose"),
            start_date=date.fromisoformat(data["start_date"]),
            end_date=date.fromisoformat(data["end_date"]),
            distance_km=data.get("distance_km"),
            route_details=data.get("route_details"),
            status=data.get("status", "submitted"),
            submitted_by=getattr(g, "current_user_id", None),
        )
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "validation_error", "message": "start_date and end_date are required"}), 400
    db.session.add(item)
    db.session.commit()
    return jsonify({"success": True, "travel": item.to_dict()}), 201
