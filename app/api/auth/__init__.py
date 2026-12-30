from flask import Blueprint, request, jsonify, current_app
from app import db, jwt
from app.models import User
from app.schemas.auth import signup_schema, login_schema, verify_otp_schema
from app.services.otp import generate_otp, verify_otp_service
from app.services.mail import send_otp_email
import pyotp
import logging

logger = logging.getLogger(__name__)

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.route("/signup", methods=["POST"])
def signup():
    """User registration endpoint."""
    try:
        from app.schemas.auth import signup_schema
        from marshmallow import ValidationError
        
        # Validate input
        try:
            data = signup_schema.load(request.json)
        except ValidationError as err:
            return jsonify({"error": "validation_error", "message": err.messages}), 400
        
        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        
        # Check for existing user
        from app.models import User
        existing_user = User.query.filter_by(email=email.lower()).first()
        if existing_user:
            return jsonify({"error": "duplicate_signup", "message": "Email already registered"}), 409
        
        # Hash password
        from bcrypt import hashpw, gensalt
        password_hash = hashpw(password.encode("utf-8"), gensalt()).decode("utf-8")
        
        # Generate OTP secret
        otp_secret = pyotp.random_base32()
        
        # Create user
        from datetime import datetime, timezone
        user = User(
            name=name,
            email=email.lower(),
            password_hash=password_hash,
            otp_secret=otp_secret,
            is_verified=False,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Send verification OTP
        try:
            otp_code = generate_otp(otp_secret, duration=current_app.config["OTP_EXPIRY"])
            send_otp_email.delay(email, otp_code, current_app.config["OTP_EXPIRY"])
        except Exception as e:
            logger.warning(f"Failed to send OTP email: {e}")
        
        return jsonify({
            "success": True,
            "message": "Account created. OTP verification email sent.",
            "user_id": user.id,
            "requires_verification": True,
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Signup error: {e}")
        return jsonify({"error": "internal_server_error", "message": "Failed to create account"}), 500


@bp.route("/login", methods=["POST"])
def login():
    """User login - initiates OTP verification."""
    try:
        from app.schemas.auth import login_schema
        from marshmallow import ValidationError
        
        # Validate input
        try:
            data = login_schema.load(request.json)
        except ValidationError as err:
            return jsonify({"error": "validation_error", "message": err.messages}), 400
        
        email = data.get("email").lower()
        password = data.get("password")
        
        # Find user
        from app.models import User
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return jsonify({"error": "invalid_credentials", "message": "Invalid email or password"}), 401
        
        # Generate OTP for login
        from app.services.otp import generate_otp, send_otp_email
        otp_code = generate_otp(user.otp_secret, duration=current_app.config["OTP_EXPIRY"])
        send_otp_email.delay(user.email, otp_code, current_app.config["OTP_EXPIRY"])
        
        return jsonify({
            "success": True,
            "message": "OTP sent to email for verification",
            "requires_otp": True,
            "user_id": user.id,
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Login error: {e}")
        return jsonify({"error": "internal_server_error", "message": "Login failed"}), 500


@bp.route("/verify-otp", methods=["POST"])
def verify_otp():
    """Verify OTP and generate JWT tokens."""
    try:
        from app.schemas.auth import verify_otp_schema
        from marshmallow import ValidationError
        
        # Validate input
        try:
            data = verify_otp_schema.load(request.json)
        except ValidationError as err:
            return jsonify({"error": "validation_error", "message": err.messages}), 400
        
        otp_code = data.get("otp_code")
        user_id = data.get("user_id")
        
        from app.models import User
        from app.services.otp import verify_otp_service
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "user_not_found", "message": "User not found"}), 404
        
        # Verify OTP
        if verify_otp_service(otp_code, user.otp_secret):
            user.is_verified = True
            db.session.commit()
            
            # Generate JWT tokens
            from flask_jwt_extended import create_access_token, create_refresh_token
            access_token = create_access_token(identity=user.id)
            refresh_token = create_refresh_token(identity=user.id)
            
            return jsonify({
                "success": True,
                "message": "OTP verified successfully",
                "is_verified": user.is_verified,
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "role": user.role if hasattr(user, 'role') else None,
                },
            }), 200
        else:
            return jsonify({"error": "invalid_otp", "message": "Invalid or expired OTP"}), 400
            
    except Exception as e:
        current_app.logger.error(f"Verify OTP error: {e}")
        return jsonify({"error": "internal_server_error", "message": "OTP verification failed"}), 500


@bp.route("/refresh", methods=["POST"])
def refresh():
    """Refresh access token using refresh token."""
    from flask_jwt_extended import get_jwt_identity, jwt_required, get_raw_jwt
    
    try:
        jwt_identity = get_jwt_identity()
        from flask_jwt_extended import create_access_token
        new_access_token = create_access_token(identity=jwt_identity)
        return jsonify({"access_token": new_access_token}), 200
    except Exception as e:
        current_app.logger.error(f"Refresh error: {e}")
        return jsonify({"error": "unauthorized", "message": "Token refresh failed"}), 401