# Schemas package for GK Construction CRM
# This module exports all Marshmallow schemas for API validation

from app.schemas.auth import signup_schema, login_schema, verify_otp_schema
from app.schemas.user import user_schema, users_schema, update_user_schema
from app.schemas.site import site_schema, sites_schema
from app.schemas.attendance import attendance_schema, attendance_list_schema
from app.schemas.labour import labour_schema, labour_list_schema
from app.schemas.material_request import material_request_schema, material_requests_schema

# Export all schemas for easy import
__all__ = [
    "signup_schema",
    "login_schema",
    "verify_otp_schema",
    "user_schema",
    "users_schema",
    "update_user_schema",
    "site_schema",
    "sites_schema",
    "attendance_schema",
    "attendance_list_schema",
    "labour_schema",
    "labour_list_schema",
    "material_request_schema",
    "material_requests_schema",
]