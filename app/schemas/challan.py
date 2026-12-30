from marshmallow import Schema, fields, validates, ValidationError


class ChallanSchema(Schema):
    id = fields.Integer(dump_only=True)
    request_number = fields.String(required=True, validate=lambda x: len(x) >= 2)
    site_id = fields.Integer(allow_none=True)
    challan_number = fields.String(required=True, validate=lambda x: len(x) >= 2)
    date = fields.DateTime(required=True)
    party_name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    vehicle_number = fields.String(allow_none=True)
    material_name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    quantity = fields.Float(required=True, validate=lambda x: x > 0)
    unit = fields.String(required=True, validate=lambda x: len(x) >= 1)
    time = fields.String(allow_none=True)
    driver_name = fields.String(allow_none=True)
    type = fields.String(required=True, validate=lambda x: x in ('incoming', 'outgoing'))
    status = fields.String(required=True, validate=lambda x: x in ('draft', 'submitted', 'approved'))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


challan_schema = ChallanSchema()
challans_schema = ChallanSchema(many=True)