from marshmallow import Schema, fields, validates, ValidationError


class PaymentSchema(Schema):
    id = fields.Integer(dump_only=True)
    party_name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    amount = fields.Float(required=True, validate=lambda x: x > 0)
    mode = fields.String(required=True, validate=lambda x: x in ('cash', 'bank', 'upi'))
    date = fields.Date(required=True)
    purpose = fields.String(allow_none=True)
    status = fields.String(required=True, validate=lambda x: x in ('pending', 'completed', 'failed'))
    transaction_id = fields.String(allow_none=True)
    remarks = fields.String(allow_none=True)
    paid_by = fields.Integer(allow_none=True)
    created_at = fields.DateTime(dump_only=True)


payment_schema = PaymentSchema()
payment_list_schema = PaymentSchema(many=True)