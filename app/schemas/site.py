from marshmallow import Schema, fields, validates, ValidationError
from app.models import Site


class SiteSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    code = fields.String(required=True, validate=lambda x: len(x) >= 2 and len(x) <= 20)
    address = fields.String(allow_none=True)
    geofence_radius = fields.Float(required=True, validate=lambda x: x > 0)
    is_active = fields.Boolean(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


site_schema = SiteSchema()
sites_schema = SiteSchema(many=True)