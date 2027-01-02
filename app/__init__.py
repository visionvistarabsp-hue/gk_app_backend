import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_jwt_extended import JWTManager
try:
    from redis import Redis
except ImportError:
    Redis = None
try:
    from flask_session import Session
except ImportError:
    Session = None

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
    if redis_url and Redis is not None:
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
    if app.redis and Session is not None:
        app.config["SESSION_TYPE"] = "redis"
        app.config["SESSION_REDIS"] = app.redis
        Session(app)

    # Register blueprints
    register_blueprints(app)

    @app.before_request
    def load_current_user():
        from flask import g, request
        g.current_user_id = None
        authorization = request.headers.get("Authorization", "")
        if authorization.startswith("Bearer "):
            try:
                from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
                verify_jwt_in_request(optional=True)
                identity = get_jwt_identity()
                g.current_user_id = int(identity) if identity is not None else None
            except Exception:
                g.current_user_id = None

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
        seed_roles_and_permissions()
        app.logger.info("Database tables created")

    return app


def seed_roles_and_permissions():
    """Seed stable application roles and permissions without overwriting existing data."""
    from app.models import Role, Permission

    permissions = [
        "view_sites", "create_sites", "update_any_site", "delete_sites",
        "view_users", "create_users", "update_any_user", "delete_users",
        "view_attendance", "mark_attendance",
        "view_labour", "create_labour", "update_labour", "delete_labour",
        "view_material_requests", "create_material_requests", "approve_material_requests",
        "view_expenses", "create_expenses", "approve_expenses",
        "view_tasks", "create_task", "update_any_task", "delete_tasks",
        "view_leaves", "create_leaves", "approve_leaves",
        "view_payments", "create_payments", "approve_payments",
        "view_vouchers", "create_vouchers", "approve_vouchers",
        "view_dprs", "create_dprs", "approve_dprs",
        "view_travel", "create_travel", "approve_travel",
        "view_salary", "create_salary", "approve_salary",
        "view_notifications",
    ]

    permission_objects = {}
    for name in permissions:
        permission = Permission.query.filter_by(name=name).first()
        if not permission:
            permission = Permission(name=name)
            db.session.add(permission)
            db.session.flush()
        permission_objects[name] = permission

    role_permissions = {
        "admin": set(permissions),
        "manager": {"view_sites", "view_attendance", "view_labour", "view_material_requests",
                    "approve_material_requests", "view_expenses", "approve_expenses",
                    "view_tasks", "create_task", "update_any_task", "view_leaves", "approve_leaves",
                    "view_payments", "approve_payments", "view_vouchers", "approve_vouchers",
                    "view_dprs", "approve_dprs", "view_travel", "view_salary", "view_notifications"},
        "supervisor": {"view_sites", "view_attendance", "mark_attendance", "view_labour",
                       "view_material_requests", "create_material_requests", "view_expenses",
                       "create_expenses", "view_tasks", "update_any_task", "view_leaves",
                       "create_leaves", "view_dprs", "create_dprs", "view_travel",
                       "create_travel", "view_notifications"},
        "accountant": {"view_sites", "view_attendance", "view_expenses", "create_expenses",
                       "approve_expenses", "view_payments", "create_payments", "approve_payments",
                       "view_vouchers", "create_vouchers", "approve_vouchers", "view_travel",
                       "create_travel", "approve_travel", "view_salary", "create_salary",
                       "approve_salary", "view_notifications"},
        "employee": {"view_attendance", "mark_attendance", "view_tasks", "view_leaves",
                     "create_leaves", "view_expenses", "create_expenses", "view_notifications"},
    }

    for role_name, permission_names in role_permissions.items():
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
            db.session.flush()
        role.permissions = [permission_objects[name] for name in permission_names]

    db.session.commit()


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
    from app.api.v1.expense import bp as expense_bp
    from app.api.v1.dpr import bp as dpr_bp
    from app.api.v1.travel import bp as travel_bp
    from app.api.v1.salary import bp as salary_bp
    from app.api.v1.notification import bp as notification_bp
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
    app.register_blueprint(expense_bp, url_prefix="/api/v1/expenses")
    app.register_blueprint(dpr_bp, url_prefix="/api/v1/dprs")
    app.register_blueprint(travel_bp, url_prefix="/api/v1/travel")
    app.register_blueprint(salary_bp, url_prefix="/api/v1/salary")
    app.register_blueprint(notification_bp, url_prefix="/api/v1/notifications")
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