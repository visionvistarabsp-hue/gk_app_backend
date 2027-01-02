from datetime import datetime
from flask import Blueprint, jsonify, g, request
from flask_jwt_extended import jwt_required
from app import db
from app.models import DPR

bp = Blueprint("dprs", __name__, url_prefix="/api/v1/dprs")


def current_user_id():
    return getattr(g, "current_user_id", None)


@bp.route("/", methods=["GET", "POST"])
@jwt_required()
def dprs():
    if request.method == "GET":
        items = DPR.query.order_by(DPR.created_at.desc()).all()
        return jsonify({"success": True, "dprs": [item.to_dict() for item in items]})
    data = request.get_json(silent=True) or {}
    if not data.get("site_id") or not data.get("dpr_number"):
        return jsonify({"error": "validation_error", "message": "site_id and dpr_number are required"}), 400
    item = DPR(
        dpr_number=data["dpr_number"],
        site_id=data["site_id"],
        author_id=current_user_id(),
        title=data.get("title"),
        content=data.get("content"),
        status=data.get("status", "draft"),
        images_paths=data.get("images_paths"),
    )
    db.session.add(item)
    db.session.commit()
    return jsonify({"success": True, "dpr": item.to_dict()}), 201


@bp.route("/<int:dpr_id>", methods=["GET", "PUT", "DELETE"])
@jwt_required()
def dpr_detail(dpr_id):
    item = db.session.get(DPR, dpr_id)
    if not item:
        return jsonify({"error": "not_found", "message": "DPR not found"}), 404
    if request.method == "GET":
        return jsonify({"success": True, "dpr": item.to_dict()})
    if request.method == "DELETE":
        db.session.delete(item)
        db.session.commit()
        return jsonify({"success": True, "message": "DPR deleted successfully"})
    data = request.get_json(silent=True) or {}
    for key in ("title", "content", "status", "images_paths"):
        if key in data:
            setattr(item, key, data[key])
    if data.get("status") == "submitted":
        item.submitted_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"success": True, "dpr": item.to_dict()})
