from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import Payment, User
from app.schemas import payment_schema, payment_list_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("payments", __name__, url_prefix="/api/v1/payments")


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
def get_payments():
    """Get all payments - with optional filtering."""
    if not check_permission("view_payments"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    query = Payment.query
    
    if status:
        query = query.filter(Payment.status == status)
    
    payments = query.order_by(Payment.created_at.desc()).all()
    return jsonify({
        "success": True,
        "payments": [payment.to_dict() for payment in payments]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_payment():
    """Create new payment - admin or accountant."""
    if not check_permission("create_payment"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = payment_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    user_id = get_current_user_id()
    user = db.session.get(User, user_id) if user_id else None
    
    payment = Payment(
        party_name=data["party_name"],
        amount=data["amount"],
        mode=data.get("mode", "cash"),
        date=data["date"],
        purpose=data.get("purpose", "Payment"),
        status="pending",
        transaction_id=data.get("transaction_id"),
        remarks=data.get("remarks"),
        paid_by=user_id if user_id else None,
    )
    db.session.add(payment)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Payment created successfully",
        "payment": payment.to_dict()
    }), 201


@bp.route("/<int:payment_id>", methods=["GET"])
@jwt_required()
def get_payment(payment_id):
    """Get payment by ID."""
    payment = Payment.query.get_or_404(payment_id)
    return jsonify({
        "success": True,
        "payment": payment.to_dict()
    })


@bp.route("/<int:payment_id>", methods=["PUT"])
@jwt_required()
def update_payment(payment_id):
    """Update payment."""
    current_user_id = get_current_user_id()
    payment = Payment.query.get_or_404(payment_id)
    
    # Check permissions: admin can update any payment
    if not check_permission("update_any_payment"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = payment_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "party_name" in data:
        payment.party_name = data["party_name"]
    if "amount" in data:
        payment.amount = data["amount"]
    if "mode" in data:
        payment.mode = data["mode"]
    if "date" in data:
        payment.date = data["date"]
    if "purpose" in data:
        payment.purpose = data["purpose"]
    if "status" in data:
        payment.status = data["status"]
    if "transaction_id" in data:
        payment.transaction_id = data["transaction_id"]
    if "remarks" in data:
        payment.remarks = data["remarks"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Payment updated successfully",
        "payment": payment.to_dict()
    })


@bp.route("/<int:payment_id>", methods=["DELETE"])
@jwt_required()
def delete_payment(payment_id):
    """Delete payment - admin only."""
    if not check_permission("delete_payments"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    payment = Payment.query.get_or_404(payment_id)
    db.session.delete(payment)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Payment deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app