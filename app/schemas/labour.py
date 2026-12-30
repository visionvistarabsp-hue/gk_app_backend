from marshmallow import Schema, fields, validates, ValidationError
from app.models import Labour


class LabourSchema(Schema):
    id = fields.Integer(dump_only=True)
    user_id = fields.Integer(required=True)
    category = fields.String(allow_none=True)
    hire_date = fields.Date(allow_none=True)
    status = fields.String(required=True, validate=lambda x: x in ('active', 'inactive', 'on_leave'))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


labour_schema = LabourSchema()
labour_list_schema = LabourSchema(many=True)