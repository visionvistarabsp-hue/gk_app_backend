from marshmallow import Schema, fields, validates, ValidationError
from app.models import MaterialRequest


class MaterialRequestSchema(Schema):
    id = fields.Integer(dump_only=True)
    request_number = fields.String(required=True, validate=lambda x: len(x) >= 2)
    requested_by = fields.Integer(allow_none=True)
    site_id = fields.Integer(allow_none=True)
    status = fields.String(required=True, validate=lambda x: x in ('draft', 'submitted', 'approved', 'rejected', 'closed'))
    item_description = fields.String(allow_none=True)
    quantity = fields.Float(required=True, validate=lambda x: x > 0)
    unit = fields.String(allow_none=True)
    estimated_cost = fields.Float(allow_none=True)
    actual_cost = fields.Float(allow_none=True)
    dispatched = fields.Boolean(dump_only=True)
    received = fields.Boolean(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


material_request_schema = MaterialRequestSchema()
material_requests_schema = MaterialRequestSchema(many=True)