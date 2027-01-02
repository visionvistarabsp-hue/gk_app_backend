from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import LeaveApplication, User, LeaveType
from app.schemas import leave_schema, leave_list_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("leaves", __name__, url_prefix="/api/v1/leaves")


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
def get_leaves():
    """Get all leave applications - with optional filtering."""
    if not check_permission("view_leaves"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    employee_id = request.args.get('employee_id', type=int)
    query = LeaveApplication.query
    
    if status:
        query = query.filter(LeaveApplication.status == status)
    if employee_id:
        query = query.filter(LeaveApplication.employee_id == employee_id)
    
    leaves = query.order_by(LeaveApplication.applied_at.desc()).all()
    return jsonify({
        "success": True,
        "leaves": [leave.to_dict() for leave in leaves]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_leave():
    """Create new leave application - employee."""
    if not check_permission("create_leave"):
        return jsonify({"error": "forbidden", "message": "Employee access required"}), 403
    
    try:
        data = leave_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    user_id = get_current_user_id()
    
    # Get leave type
    leave_type_obj = db.session.get(LeaveType, data["leave_type_id"]) if data.get("leave_type_id") else None
    
    leave = LeaveApplication(
        employee_id=user_id,
        employee_name=data["employee_name"],
        leave_type_id=data["leave_type_id"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        days=data["days"],
        reason=data.get("reason", ""),
        status="pending",
    )
    db.session.add(leave)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Leave application created successfully",
        "leave": leave.to_dict()
    }), 201


@bp.route("/<int:leave_id>", methods=["GET"])
@jwt_required()
def get_leave(leave_id):
    """Get leave application by ID."""
    leave = LeaveApplication.query.get_or_404(leave_id)
    return jsonify({
        "success": True,
        "leave": leave.to_dict()
    })


@bp.route("/<int:leave_id>", methods=["PUT"])
@jwt_required()
def update_leave(leave_id):
    """Update leave application - admin."""
    current_user_id = get_current_user_id()
    leave = LeaveApplication.query.get_or_404(leave_id)
    
    # Check permissions: admin can update any leave
    if not check_permission("update_any_leave"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = leave_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "status" in data:
        leave.status = data["status"]
    if "approved_by" in data:
        leave.approved_by = data["approved_by"]
    if "approved_at" in data:
        leave.approved_at = data["approved_at"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Leave application updated successfully",
        "leave": leave.to_dict()
    })


@bp.route("/<int:leave_id>", methods=["DELETE"])
@jwt_required()
def delete_leave(leave_id):
    """Delete leave - admin only."""
    if not check_permission("delete_leaves"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    leave = LeaveApplication.query.get_or_404(leave_id)
    db.session.delete(leave)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Leave application deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app