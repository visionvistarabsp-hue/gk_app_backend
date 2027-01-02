from datetime import date
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models import SalaryPayment

bp = Blueprint("salary", __name__, url_prefix="/api/v1/salary")


@bp.route("/", methods=["GET", "POST"])
@jwt_required()
def salary():
    if request.method == "GET":
        items = SalaryPayment.query.order_by(SalaryPayment.created_at.desc()).all()
        return jsonify({"success": True, "salary": [item.to_dict() for item in items]})
    data = request.get_json(silent=True) or {}
    try:
        basic = float(data["basic_salary"])
        deductions = float(data.get("deductions", 0))
        net = basic - deductions
        item = SalaryPayment(
            labour_id=int(data["labour_id"]),
            payment_date=date.fromisoformat(data["payment_date"]),
            basic_salary=basic,
            deductions=deductions,
            net_amount=max(net, 0),
            status=data.get("status", "pending"),
            payment_method=data.get("payment_method"),
            transaction_id=data.get("transaction_id"),
        )
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "validation_error", "message": "labour_id, payment_date and basic_salary are required"}), 400
    db.session.add(item)
    db.session.commit()
    return jsonify({"success": True, "salary": item.to_dict()}), 201
