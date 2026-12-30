from marshmallow import Schema, fields, validates, ValidationError
from app.models import User


class UserSchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    email = fields.String(required=True, validate=lambda x: "@" in x)
    is_verified = fields.Boolean(dump_only=True)
    is_active = fields.Boolean(dump_only=True)
    role = fields.String(dump_only=True)
    login_count = fields.Integer(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @validates("email")
    def validate_email_unique(self, value):
        from app.models import User
        existing = User.query.filter_by(email=value.lower()).first()
        if existing:
            raise ValidationError("Email already registered")


user_schema = UserSchema()
users_schema = UserSchema(many=True)


class UpdateUserSchema(Schema):
    name = fields.String(validate=lambda x: len(x) >= 2)
    email = fields.String(validate=lambda x: "@" in x)


update_user_schema = UpdateUserSchema()