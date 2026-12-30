from marshmallow import Schema, fields, validates, ValidationError
from app.models import User


class SignupSchema(Schema):
    name = fields.String(required=True, validate=lambda x: len(x) >= 2)
    email = fields.String(required=True, validate=lambda x: "@" in x)
    password = fields.String(required=True, validate=lambda x: len(x) >= 8)

    @validates("email")
    def validate_email_unique(self, value):
        from app.models import User
        existing = User.query.filter_by(email=value.lower()).first()
        if existing:
            raise ValidationError("Email already registered")


class LoginSchema(Schema):
    email = fields.String(required=True, validate=lambda x: "@" in x)
    password = fields.String(required=True)


class VerifyOTPSchema(Schema):
    otp_code = fields.String(required=True)
    user_id = fields.Integer(required=True)


class RefreshSchema(Schema):
    pass  # JWT refresh handled by header


class CheckEmailSchema(Schema):
    email = fields.String(required=True, validate=lambda x: "@" in x)


# Module-level schema instances for import compatibility
signup_schema = SignupSchema()
login_schema = LoginSchema()
verify_otp_schema = VerifyOTPSchema()