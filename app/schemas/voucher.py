from marshmallow import Schema, fields, validates, ValidationError


class VoucherSchema(Schema):
    id = fields.Integer(dump_only=True)
    voucher_number = fields.String(required=True, validate=lambda x: len(x) >= 2)
    date = fields.Date(required=True)
    aCShri = fields.String(required=True, validate=lambda x: len(x) >= 2)
    for_ = fields.String(required=True, validate=lambda x: len(x) >= 2)
    receivedTheSumOf = fields.String(required=True, validate=lambda x: len(x) >= 1)
    receiverName = fields.String(required=True, validate=lambda x: len(x) >= 2)
    amountInNumbers = fields.String(required=True, validate=lambda x: len(x) >= 1)
    amountInWords = fields.String(required=True, validate=lambda x: len(x) >= 1)
    paymentMode = fields.String(required=True, validate=lambda x: x in ('cash', 'bank', 'upi'))
    siteOrDepartment = fields.String(required=True, validate=lambda x: len(x) >= 2)
    remarks = fields.String(allow_none=True)
    status = fields.String(required=True, validate=lambda x: x in ('draft', 'submitted', 'approved'))
    created_by = fields.Integer(allow_none=True)
    created_at = fields.DateTime(dump_only=True)


voucher_schema = VoucherSchema()
voucher_list_schema = VoucherSchema(many=True)
vouchers_schema = VoucherSchema(many=True)