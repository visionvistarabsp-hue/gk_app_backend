from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import Challan, Site, User
from app.schemas import challan_schema, challans_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("challans", __name__, url_prefix="/api/v1/challans")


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
def get_challans():
    """Get all challans - with optional filtering."""
    if not check_permission("view_challans"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    site_id = request.args.get('site_id', type=int)
    query = Challan.query
    
    if status:
        query = query.filter(Challan.status == status)
    if site_id:
        query = query.filter(Challan.site_id == site_id)
    
    challans = query.order_by(Challan.created_at.desc()).all()
    return jsonify({
        "success": True,
        "challans": [challan.to_dict() for challan in challans]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_challan():
    """Create new challan - admin or supervisor."""
    if not check_permission("create_challan"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = challan_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    user_id = get_current_user_id()
    user = db.session.get(User, user_id) if user_id else None
    
    challan = Challan(
        request_number=data["request_number"],
        site_id=data.get("site_id"),
        challan_number=data["challan_number"],
        date=data["date"],
        party_name=data["party_name"],
        vehicle_number=data.get("vehicle_number"),
        material_name=data["material_name"],
        quantity=data["quantity"],
        unit=data["unit"],
        time=data.get("time"),
        driver_name=data.get("driver_name"),
        type=data["type"],
        status="draft",
        requested_by=user_id if user_id else None,
    )
    db.session.add(challan)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Challan created successfully",
        "challan": challan.to_dict()
    }), 201


@bp.route("/<int:challan_id>", methods=["GET"])
@jwt_required()
def get_challan(challan_id):
    """Get challan by ID."""
    challan = Challan.query.get_or_404(challan_id)
    return jsonify({
        "success": True,
        "challan": challan.to_dict()
    })


@bp.route("/<int:challan_id>", methods=["PUT"])
@jwt_required()
def update_challan(challan_id):
    """Update challan."""
    current_user_id = get_current_user_id()
    challan = Challan.query.get_or_404(challan_id)
    
    # Check permissions: admin can update any challan
    if not check_permission("update_any_challan"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = challan_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "status" in data:
        challan.status = data["status"]
    if "party_name" in data:
        challan.party_name = data["party_name"]
    if "material_name" in data:
        challan.material_name = data["material_name"]
    if "quantity" in data:
        challan.quantity = data["quantity"]
    if "unit" in data:
        challan.unit = data["unit"]
    if "type" in data:
        challan.type = data["type"]
    if "vehicle_number" in data:
        challan.vehicle_number = data["vehicle_number"]
    if "driver_name" in data:
        challan.driver_name = data["driver_name"]
    if "site_id" in data:
        challan.site_id = data["site_id"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Challan updated successfully",
        "challan": challan.to_dict()
    })


@bp.route("/<int:challan_id>", methods=["DELETE"])
@jwt_required()
def delete_challan(challan_id):
    """Delete challan - admin only."""
    if not check_permission("delete_challans"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    challan = Challan.query.get_or_404(challan_id)
    db.session.delete(challan)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Challan deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app