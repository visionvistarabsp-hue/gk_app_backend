from marshmallow import Schema, fields, validates, ValidationError
from app.models import Attendance


class AttendanceSchema(Schema):
    id = fields.Integer(dump_only=True)
    user_id = fields.Integer(required=True)
    site_id = fields.Integer(allow_none=True)
    attendance_type = fields.String(required=True)
    latitude = fields.Float(required=True)
    longitude = fields.Float(required=True)
    accuracy = fields.Float(allow_none=True)
    method = fields.String(required=True, validate=lambda x: x in ('gps', 'beacon', 'manual'))
    status = fields.String(required=True, validate=lambda x: x in ('present', 'absent', 'late', 'left'))
    timestamp = fields.DateTime(dump_only=True)
    created_at = fields.DateTime(dump_only=True)


attendance_schema = AttendanceSchema()
attendance_list_schema = AttendanceSchema(many=True)