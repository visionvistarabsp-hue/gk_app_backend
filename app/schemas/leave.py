from marshmallow import Schema, fields, validates, ValidationError


class LeaveSchema(Schema):
    id = fields.Integer(dump_only=True)
    employee_id = fields.Integer(required=True)
    employee_name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    leave_type_id = fields.Integer(required=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)
    days = fields.Integer(required=True, validate=lambda x: x > 0)
    reason = fields.String(allow_none=True)
    status = fields.String(required=True, validate=lambda x: x in ('pending', 'approved', 'rejected'))
    approved_by = fields.Integer(allow_none=True)
    approved_at = fields.DateTime(allow_none=True)
    applied_at = fields.DateTime(dump_only=True)


leave_schema = LeaveSchema()
leave_list_schema = LeaveSchema(many=True)