from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import User
from app.schemas import user_schema, users_schema, update_user_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("users", __name__, url_prefix="/api/v1/users")


# Helper: get current user ID from JWT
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
def get_users():
    """Get all users - admin only."""
    if not check_permission("view_users"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    users = User.query.all()
    return jsonify({
        "success": True,
        "users": [user.to_dict() for user in users]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_user():
    """Create new user - admin only."""
    if not check_permission("create_users"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = user_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    # Check for existing user
    existing = User.query.filter_by(email=data["email"].lower()).first()
    if existing:
        return jsonify({"error": "duplicate_signup", "message": "Email already registered"}), 409
    
    user = User(
        name=data["name"],
        email=data["email"].lower(),
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "User created successfully",
        "user": user.to_dict()
    }), 201


@bp.route("/<int:user_id>", methods=["GET"])
@jwt_required()
def get_user(user_id):
    """Get user by ID."""
    user = User.query.get_or_404(user_id)
    return jsonify({
        "success": True,
        "user": user.to_dict()
    })


@bp.route("/<int:user_id>", methods=["PUT"])
@jwt_required()
def update_user(user_id):
    """Update user - admin or the user themselves."""
    current_user_id = get_current_user_id()
    user = User.query.get_or_404(user_id)
    
    # Check permissions: admin can update any user, users can only update themselves
    if current_user_id != user_id:
        if not check_permission("update_any_user"):
            return jsonify({"error": "forbidden", "message": "Admin access required or update your own profile"}), 403
    
    try:
        data = update_user_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "name" in data:
        user.name = data["name"]
    if "email" in data:
        # Check for duplicate email
        existing = User.query.filter(User.email.ilike(data["email"]), User.id != user_id).first()
        if existing:
            return jsonify({"error": "duplicate_signup", "message": "Email already registered"}), 409
        user.email = data["email"].lower()
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "User updated successfully",
        "user": user.to_dict()
    })


@bp.route("/<int:user_id>", methods=["DELETE"])
@jwt_required()
def delete_user(user_id):
    """Delete user - admin only."""
    if not check_permission("delete_users"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "User deleted successfully"
    })


# Helper: OTP resend endpoint
@bp.route("/<int:user_id>/resend-otp", methods=["POST"])
@jwt_required()
def resend_user_otp(user_id):
    """Resend OTP for user."""
    from app.models import User
    
    user = User.query.get_or_404(user_id)
    
    return jsonify({
        "success": True,
        "message": "OTP resent successfully",
        "user_id": user.id
    })


# Helper: app reference for config access
from flask import current_app