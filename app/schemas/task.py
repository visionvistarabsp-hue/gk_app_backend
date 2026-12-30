from marshmallow import Schema, fields, validates, ValidationError


class TaskSchema(Schema):
    id = fields.Integer(dump_only=True)
    title = fields.String(required=True, validate=lambda x: len(x) >= 2)
    description = fields.String(allow_none=True)
    assigned_to = fields.String(allow_none=True)
    site_id = fields.Integer(allow_none=True)
    priority = fields.String(required=True, validate=lambda x: x in ('low', 'medium', 'high'))
    status = fields.String(required=True, validate=lambda x: x in ('pending', 'in-progress', 'completed'))
    start_date = fields.Date(allow_none=True)
    due_date = fields.Date(allow_none=True)
    created_at = fields.DateTime(dump_only=True)
    completed_at = fields.DateTime(allow_none=True)


task_schema = TaskSchema()
task_list_schema = TaskSchema(many=True)