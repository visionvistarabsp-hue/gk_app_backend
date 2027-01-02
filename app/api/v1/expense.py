from datetime import date, datetime
from flask import Blueprint, jsonify, g, request
from flask_jwt_extended import jwt_required
from app import db
from app.models import Expense

bp = Blueprint("expenses", __name__, url_prefix="/api/v1/expenses")


def current_user_id():
    return getattr(g, "current_user_id", None)


def can(permission):
    from app.models import User
    user_id = current_user_id()
    user = db.session.get(User, user_id) if user_id else None
    if not user:
        return False
    return any(permission in [item.name for item in role.permissions] for role in user.roles)


@bp.route("/", methods=["GET"])
@jwt_required()
def list_expenses():
    if not can("view_expenses"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    query = Expense.query
    if request.args.get("status"):
        query = query.filter_by(status=request.args["status"])
    if request.args.get("site_id", type=int):
        query = query.filter_by(site_id=request.args.get("site_id", type=int))
    return jsonify({"success": True, "expenses": [item.to_dict() for item in query.order_by(Expense.created_at.desc()).all()]})


@bp.route("/", methods=["POST"])
@jwt_required()
def create_expense():
    if not can("create_expenses"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    data = request.get_json(silent=True) or {}
    try:
        amount = float(data["amount"])
        expense_date = date.fromisoformat(str(data["date"]))
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "validation_error", "message": "amount and date are required"}), 400
    expense_type = data.get("expense_type", data.get("title"))
    if expense_type not in {"travel", "petrol", "material", "other"}:
        return jsonify({"error": "validation_error", "message": "Invalid expense_type"}), 400
    if amount <= 0:
        return jsonify({"error": "validation_error", "message": "amount must be greater than zero"}), 400
    expense = Expense(
        expense_type=expense_type,
        amount=amount,
        date=expense_date,
        description=data.get("description"),
        receipt_path=data.get("receipt_path"),
        site_id=data.get("site_id"),
        labour_id=data.get("labour_id"),
        submitted_by=current_user_id(),
        status=data.get("status", "pending"),
    )
    db.session.add(expense)
    db.session.commit()
    return jsonify({"success": True, "message": "Expense created successfully", "expense": expense.to_dict()}), 201


@bp.route("/<int:expense_id>", methods=["GET", "PUT", "DELETE"])
@jwt_required()
def expense_detail(expense_id):
    expense = db.session.get(Expense, expense_id)
    if not expense:
        return jsonify({"error": "not_found", "message": "Expense not found"}), 404
    if request.method == "GET":
        if not can("view_expenses"):
            return jsonify({"error": "forbidden", "message": "Access denied"}), 403
        return jsonify({"success": True, "expense": expense.to_dict()})
    if request.method == "DELETE":
        if not can("approve_expenses"):
            return jsonify({"error": "forbidden", "message": "Access denied"}), 403
        db.session.delete(expense)
        db.session.commit()
        return jsonify({"success": True, "message": "Expense deleted successfully"})
    if not can("approve_expenses") and expense.submitted_by != current_user_id():
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    data = request.get_json(silent=True) or {}
    if "status" in data:
        if not can("approve_expenses"):
            return jsonify({"error": "forbidden", "message": "Only approvers can change status"}), 403
        if data["status"] not in {"pending", "approved", "rejected"}:
            return jsonify({"error": "validation_error", "message": "Invalid status"}), 400
        expense.status = data["status"]
        if data["status"] == "approved":
            expense.approved_by = current_user_id()
            expense.approved_at = datetime.utcnow()
    if "amount" in data:
        try:
            amount = float(data["amount"])
            if amount <= 0:
                raise ValueError
            expense.amount = amount
        except (TypeError, ValueError):
            return jsonify({"error": "validation_error", "message": "Invalid amount"}), 400
    if "description" in data:
        expense.description = data["description"]
    db.session.commit()
    return jsonify({"success": True, "message": "Expense updated successfully", "expense": expense.to_dict()})
