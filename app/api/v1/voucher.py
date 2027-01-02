from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import Voucher, User
from app.schemas import voucher_schema, voucher_list_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app


bp = Blueprint("vouchers", __name__, url_prefix="/api/v1/vouchers")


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
def get_vouchers():
    """Get all vouchers - with optional filtering."""
    if not check_permission("view_vouchers"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    status = request.args.get('status')
    query = Voucher.query
    
    if status:
        query = query.filter(Voucher.status == status)
    
    vouchers = query.order_by(Voucher.created_at.desc()).all()
    return jsonify({
        "success": True,
        "vouchers": [voucher.to_dict() for voucher in vouchers]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_voucher():
    """Create new voucher - admin or accountant."""
    if not check_permission("create_voucher"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = voucher_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    user_id = get_current_user_id()
    user = db.session.get(User, user_id) if user_id else None
    
    voucher_kwargs = {
        "voucher_number": data["voucher_number"],
        "date": data["date"],
        "aCShri": data.get("aCShri", "GK Construction"),
        "for_": data.get("for", "Monthly salary"),
        "receivedTheSumOf": data.get("receivedTheSumOf", "₹0"),
        "receiverName": data.get("receiverName", "Receiver"),
        "amountInNumbers": data.get("amountInNumbers", "0"),
        "amountInWords": data.get("amountInWords", "Zero"),
        "paymentMode": data.get("paymentMode", "bank"),
        "siteOrDepartment": data.get("siteOrDepartment", "Finance"),
        "remarks": data.get("remarks", ""),
        "status": "draft",
        "created_by": user_id if user_id else None,
    }
    voucher = Voucher(**voucher_kwargs)
    db.session.add(voucher)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Voucher created successfully",
        "voucher": voucher.to_dict()
    }), 201


@bp.route("/<int:voucher_id>", methods=["GET"])
@jwt_required()
def get_voucher(voucher_id):
    """Get voucher by ID."""
    voucher = Voucher.query.get_or_404(voucher_id)
    return jsonify({
        "success": True,
        "voucher": voucher.to_dict()
    })


@bp.route("/<int:voucher_id>", methods=["PUT"])
@jwt_required()
def update_voucher(voucher_id):
    """Update voucher."""
    current_user_id = get_current_user_id()
    voucher = Voucher.query.get_or_404(voucher_id)
    
    # Check permissions: admin can update any voucher
    if not check_permission("update_any_voucher"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    try:
        data = voucher_schema.load(request.json, partial=True)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    if "voucher_number" in data:
        voucher.voucher_number = data["voucher_number"]
    if "date" in data:
        voucher.date = data["date"]
    if "aCShri" in data:
        voucher.aCShri = data["aCShri"]
    if "for" in data:
        voucher.for_ = data["for"]
    if "receivedTheSumOf" in data:
        voucher.receivedTheSumOf = data["receivedTheSumOf"]
    if "receiverName" in data:
        voucher.receiverName = data["receiverName"]
    if "amountInNumbers" in data:
        voucher.amountInNumbers = data["amountInNumbers"]
    if "amountInWords" in data:
        voucher.amountInWords = data["amountInWords"]
    if "paymentMode" in data:
        voucher.paymentMode = data["paymentMode"]
    if "siteOrDepartment" in data:
        voucher.siteOrDepartment = data["siteOrDepartment"]
    if "remarks" in data:
        voucher.remarks = data["remarks"]
    if "status" in data:
        voucher.status = data["status"]
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Voucher updated successfully",
        "voucher": voucher.to_dict()
    })


@bp.route("/<int:voucher_id>", methods=["DELETE"])
@jwt_required()
def delete_voucher(voucher_id):
    """Delete voucher - admin only."""
    if not check_permission("delete_vouchers"):
        return jsonify({"error": "forbidden", "message": "Admin access required"}), 403
    
    voucher = Voucher.query.get_or_404(voucher_id)
    db.session.delete(voucher)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Voucher deleted successfully"
    })


# Helper: app reference for config access
from flask import current_app