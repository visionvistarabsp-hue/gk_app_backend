from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import MaterialRequest, User
from app.schemas import material_request_schema, material_requests_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("material_requests", __name__, url_prefix="/api/v1/material_requests")


def get_current_user_id():
    """Get the current user ID from JWT context."""
    from flask import g
    return getattr(g, 'current_user_id', None)


def check_permission(permission_name):
    """Check if current user has the required permission."""
    from flask import g
    from app.models import Role, Permission

    user_id = getattr(g, 'current_user_id', None)
    if not user_id:
        return False

    user = db.session.get(User, user_id)
    if not user:
        return False

    # Check user's roles for the required permission
    for role in user.roles:
        if permission_name in role.permissions:
            return True

    return False


@bp.route("/", methods=["GET"])
@jwt_required()
def get_material_requests():
    """Get all material requests - with optional filtering."""
    if not check_permission("view_material_requests"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    site_id = request.args.get('site_id', type=int)
    query = MaterialRequest.query
    
    if status:
        query = query.filter(MaterialRequest.status == status)
    if site_id:
        query = query.filter(MaterialRequest.site_id == site_id)
    
    requests = query.order_by(MaterialRequest.created_at.desc()).all()
    return jsonify({
        "success": True,
        "requests": [req.to_dict() for req in requests]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_material_request():
    """Create new material request - admin or requester."""
    if not check_permission("create_material_request"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = material_request_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    # Check for existing request with same number
    existing = MaterialRequest.query.filter_by(request_number=data["request_number"]).first()
    if existing:
        return jsonify({"error": "duplicate_signup", "message": "Request number already exists"}), 409
    
    user_id = get_current_user_id()
    user = db.session.get(User, user_id) if user_id else None
    
    request_obj = MaterialRequest(
        request_number=data["request_number"],
        requested_by=user_id if user_id else None,
        site_id=data.get("site_id"),
        status="draft",
        item_description=data.get("item_description"),
        quantity=data["quantity"],
        unit=data.get("unit"),
        estimated_cost=data.get("estimated_cost"),
        actual_cost=data.get("actual_cost"),
    )
    db.session.add(request_obj)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Material request created successfully",
        "request": request_obj.to_dict()
    }), 201


@bp.route("/<int:request_id>", methods=["GET"])
@jwt_required()
def get_material_request(request_id):
    """Get material request by ID."""
    req = MaterialRequest.query.get_or_404(request_id)
    return jsonify({
        "success": True,
        "request": req.to_dict()
    })


@bp.route("/<int:request_id>", methods=["PUT"])
@jwt_required()
def update_material_request(request_id):
    """Update material request."""
    current_user_id = get_current_user_id()
    req = MaterialRequest.query.get_or_404(request_id)
    
    # Check permissions: admin can update any request
    if not check_permission("update_any_material_request"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = material_request_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "status" in data:
        req.status = data["status"]
    if "item_description" in data:
        req.item_description = data["item_description"]
    if "quantity" in data:
        req.quantity = data["quantity"]
    if "unit" in data:
        req.unit = data["unit"]
    if "estimated_cost" in data:
        req.estimated_cost = data["estimated_cost"]
    if "actual_cost" in data:
        req.actual_cost = data["actual_cost"]
    if "dispatched" in data:
        req.dispatched = data["dispatched"]
    if "received" in data:
        req.received = data["received"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Material request updated successfully",
        "request": req.to_dict()
    })


@bp.route("/<int:request_id>", methods=["DELETE"])
@jwt_required()
def delete_material_request(request_id):
    """Delete material request - admin only."""
    if not check_permission("delete_material_request"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    req = MaterialRequest.query.get_or_404(request_id)
    db.session.delete(req)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Material request deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app