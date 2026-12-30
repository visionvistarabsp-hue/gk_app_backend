import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from redis import Redis
from flask_session import Session

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()


def create_app(config_name="default"):
    """Application factory function."""
    from app.config import config

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ALLOWED_ORIGINS"]}})

    # Initialize Redis
    redis_url = app.config.get("REDIS_URL")
    if redis_url:
        try:
            app.redis = Redis.from_url(redis_url)
            app.redis.ping()
            app.logger.info("Redis connection established")
        except Exception as e:
            app.logger.warning(f"Redis connection failed: {e}")
            app.redis = None
    else:
        app.redis = None

    # Set up session interface with Redis if available
    if app.redis:
        app.config["SESSION_TYPE"] = "redis"
        app.config["SESSION_REDIS"] = app.redis
        Session(app)

    # Register blueprints
    register_blueprints(app)

    # Register error handlers
    register_error_handlers(app)

    # Create database tables
    with app.app_context():
        from app.models import (
            user,
            role,
            company_setting,
            site,
            user_site_assignment,
            attendance,
            labour,
            salary_rate_history,
            salary_payment,
            voucher,
            payment,
            expense,
            travel,
            material_request,
            inventory,
            stock_movement,
            dpr,
            challan,
            task,
            leave_application,
            notification,
            uploaded_file,
            audit_log,
            Role,
            User,
            LeaveType,
        )

        db.create_all()
        app.logger.info("Database tables created")

    return app


def register_blueprints(app):
    """Register all Flask blueprints."""
    from app.api.auth import bp as auth_bp
    from app.api.v1.users import bp as users_bp
    from app.api.v1.sites import bp as sites_bp
    from app.api.v1.attendance import bp as attendance_bp
    from app.api.v1.labour import bp as labour_bp
    from app.api.v1.material_request import bp as material_request_bp
    from app.api.v1.challan import bp as challan_bp
    from app.api.v1.task import bp as task_bp
    from app.api.v1.leave import bp as leave_bp
    from app.api.v1.payment import bp as payment_bp
    from app.api.v1.voucher import bp as voucher_bp
    from app.api.v1 import bp as v1_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(users_bp, url_prefix="/api/v1/users")
    app.register_blueprint(sites_bp, url_prefix="/api/v1/sites")
    app.register_blueprint(attendance_bp, url_prefix="/api/v1/attendance")
    app.register_blueprint(labour_bp, url_prefix="/api/v1/labour")
    app.register_blueprint(material_request_bp, url_prefix="/api/v1/material_requests")
    app.register_blueprint(challan_bp, url_prefix="/api/v1/challans")
    app.register_blueprint(task_bp, url_prefix="/api/v1/tasks")
    app.register_blueprint(leave_bp, url_prefix="/api/v1/leaves")
    app.register_blueprint(payment_bp, url_prefix="/api/v1/payments")
    app.register_blueprint(voucher_bp, url_prefix="/api/v1/vouchers")
    app.register_blueprint(v1_bp, url_prefix="/api/v1")

    # Health check endpoint
    @app.get("/health")
    def health():
        return {"status": "ok", "message": "GK Construction CRM API is running"}, 200

    return app


def register_error_handlers(app):
    """Register centralized error handlers."""
    
    @app.errorhandler(404)
    def not_found(error):
        return {"error": "not_found", "message": "The requested endpoint does not exist"}, 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return {"error": "method_not_allowed", "message": "Method not allowed for this endpoint"}, 405

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "internal_server_error", "message": "An unexpected error occurred"}, 500

    @app.errorhandler(400)
    def bad_request(error):
        return {"error": "bad_request", "message": "Bad request"}, 400

    @app.errorhandler(422)
    def unprocessable(error):
        return {"error": "unprocessable_entity", "message": "Unprocessable entity"}, 422

    @app.errorhandler(401)
    def unauthorized(error):
        return {"error": "unauthorized", "message": "Unauthorized access"}, 401

    @app.errorhandler(403)
    def forbidden(error):
        return {"error": "forbidden", "message": "Forbidden access"}, 403