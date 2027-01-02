from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import Task, User
from app.schemas import task_schema, task_list_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("tasks", __name__, url_prefix="/api/v1/tasks")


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
def get_tasks():
    """Get all tasks - with optional filtering."""
    if not check_permission("view_tasks"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    query = Task.query
    
    if status:
        query = query.filter(Task.status == status)
    
    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({
        "success": True,
        "tasks": [task.to_dict() for task in tasks]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_task():
    """Create new task - admin or supervisor."""
    if not check_permission("create_task"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = task_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    user_id = get_current_user_id()
    user = db.session.get(User, user_id) if user_id else None
    
    task = Task(
        title=data["title"],
        description=data.get("description"),
        assigned_to=data.get("assignedTo", user.name if user else "Supervisor"),
        site_id=data.get("siteId"),
        priority=data.get("priority", "medium"),
        status="pending",
        created_by=user_id if user_id else None,
    )
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Task created successfully",
        "task": task.to_dict()
    }), 201


@bp.route("/<int:task_id>", methods=["GET"])
@jwt_required()
def get_task(task_id):
    """Get task by ID."""
    task = Task.query.get_or_404(task_id)
    return jsonify({
        "success": True,
        "task": task.to_dict()
    })


@bp.route("/<int:task_id>", methods=["PUT"])
@jwt_required()
def update_task(task_id):
    """Update task."""
    current_user_id = get_current_user_id()
    task = Task.query.get_or_404(task_id)
    
    # Check permissions: admin can update any task
    if not check_permission("update_any_task"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = task_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "title" in data:
        task.title = data["title"]
    if "description" in data:
        task.description = data["description"]
    if "assigned_to" in data:
        task.assigned_to = data["assigned_to"]
    if "site_id" in data:
        task.site_id = data["site_id"]
    if "priority" in data:
        task.priority = data["priority"]
    if "status" in data:
        task.status = data["status"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Task updated successfully",
        "task": task.to_dict()
    })


@bp.route("/<int:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id):
    """Delete task - admin only."""
    if not check_permission("delete_tasks"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Task deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app