from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import Site, User
from app.schemas import site_schema, sites_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("sites", __name__, url_prefix="/api/v1/sites")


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
def get_sites():
    """Get all sites - with optional filtering."""
    if not check_permission("view_sites"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    sites = Site.query.all()
    return jsonify({
        "success": True,
        "sites": [site.to_dict() for site in sites]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_site():
    """Create new site - admin only."""
    if not check_permission("create_sites"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = site_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    # Check for duplicate site code
    existing = Site.query.filter_by(code=data["code"].upper()).first()
    if existing:
        return jsonify({"error": "duplicate_signup", "message": "Site code already exists"}), 409
    
    site = Site(
        name=data["name"],
        code=data["code"].upper(),
        address=data.get("address"),
    )
    db.session.add(site)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Site created successfully",
        "site": site.to_dict()
    }), 201


@bp.route("/<int:site_id>", methods=["GET"])
@jwt_required()
def get_site(site_id):
    """Get site by ID."""
    site = Site.query.get_or_404(site_id)
    return jsonify({
        "success": True,
        "site": site.to_dict()
    })


@bp.route("/<int:site_id>", methods=["PUT"])
@jwt_required()
def update_site(site_id):
    """Update site - admin or site manager."""
    current_user_id = get_current_user_id()
    site = Site.query.get_or_404(site_id)
    
    # Check permissions: admin can update any site
    if not check_permission("update_any_site"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = site_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "name" in data:
        site.name = data["name"]
    if "code" in data:
        # Check for duplicate site code
        existing = Site.query.filter(Site.code.ilike(data["code"]), Site.id != site_id).first()
        if existing:
            return jsonify({"error": "duplicate_signup", "message": "Site code already exists"}), 409
        site.code = data["code"].upper()
    if "address" in data:
        site.address = data["address"]
    
    # Update geofence radius if provided
    if "geofence_radius" in data:
        site.geofence_radius = data["geofence_radius"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Site updated successfully",
        "site": site.to_dict()
    })


@bp.route("/<int:site_id>", methods=["DELETE"])
@jwt_required()
def delete_site(site_id):
    """Delete site - admin only."""
    if not check_permission("delete_sites"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    site = Site.query.get_or_404(site_id)
    db.session.delete(site)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Site deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app