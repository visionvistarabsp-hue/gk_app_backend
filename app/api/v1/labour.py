from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import Labour, User
from app.schemas import labour_schema, labour_list_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("labour", __name__, url_prefix="/api/v1/labour")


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
def get_labours():
    """Get all labourers - with optional filtering."""
    if not check_permission("view_labours"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    query = Labour.query
    
    if status:
        query = query.filter(Labour.status == status)
    
    labours = query.all()
    return jsonify({
        "success": True,
        "labours": [labour.to_dict() for labour in labours]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_labour():
    """Create new labourer - admin only."""
    if not check_permission("create_labour"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = labour_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    # Check for existing labour user relationship
    existing = Labour.query.filter_by(user_id=data["user_id"]).first()
    if existing:
        return jsonify({"error": "duplicate_signup", "message": "Labour already exists for this user"}), 409
    
    user = db.session.get(User, data["user_id"])
    if not user:
        return jsonify({"error": "user_not_found", "message": "User not found"}), 404
    
    labour = Labour(
        user_id=data["user_id"],
        category=data.get("category"),
        hire_date=data.get("hire_date"),
    )
    db.session.add(labour)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Labour created successfully",
        "labour": labour.to_dict()
    }), 201


@bp.route("/<int:labour_id>", methods=["GET"])
@jwt_required()
def get_labour(labour_id):
    """Get labourer by ID."""
    labour = Labour.query.get_or_404(labour_id)
    return jsonify({
        "success": True,
        "labour": labour.to_dict()
    })


@bp.route("/<int:labour_id>", methods=["PUT"])
@jwt_required()
def update_labour(labour_id):
    """Update labourer."""
    current_user_id = get_current_user_id()
    labour = Labour.query.get_or_404(labour_id)
    
    # Check permissions: admin can update any labour
    if not check_permission("update_any_labour"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = labour_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "category" in data:
        labour.category = data["category"]
    if "hire_date" in data:
        labour.hire_date = data["hire_date"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Labour updated successfully",
        "labour": labour.to_dict()
    })


@bp.route("/<int:labour_id>", methods=["DELETE"])
@jwt_required()
def delete_labour(labour_id):
    """Delete labourer - admin only."""
    if not check_permission("delete_labour"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    labour = Labour.query.get_or_404(labour_id)
    db.session.delete(labour)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Labour deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app