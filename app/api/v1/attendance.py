from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app import db
from app.models import User, Site, Attendance
from app.schemas import attendance_schema, attendance_list_schema
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask import g, current_app
import math


bp = Blueprint("attendance", __name__, url_prefix="/api/v1/attendance")


def get_current_user_id():
    """Get the current user ID from JWT context."""
    from flask import g
    return getattr(g, 'current_user_id', None)


def check_permission(permission_name):
    """Check if current user has the required permission."""
    from flask import g
    from app.models import Role, Permission

    user_id = getattr(g, 'current_user_id', None)
    if not user_id:
        return False

    user = db.session.get(User, user_id)
    if not user:
        return False

    # Check user's roles for the required permission
    for role in user.roles:
        if permission_name in role.permissions:
            return True

    return False


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great-circle distance between two points
    on the Earth's surface using the Haversine formula.
    
    Returns distance in meters.
    """
    R = 6371000  # Earth radius in meters
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


@bp.route("/", methods=["GET"])
@jwt_required()
def get_attendances():
    """Get all attendances - with optional filtering by user/site."""
    if not check_permission("view_attendance"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    user_id = request.args.get('user_id', type=int)
    site_id = request.args.get('site_id', type=int)
    
    query = Attendance.query
    
    if user_id:
        query = query.filter_by(user_id=user_id)
    if site_id:
        query = query.filter_by(site_id=site_id)
    
    attendances = query.order_by(Attendance.timestamp.desc()).all()
    return jsonify({
        "success": True,
        "attendances": [att.to_dict() for att in attendances]
    })


@bp.route("/", methods=["POST"])
@jwt_required()
def create_attendance():
    """Create attendance record - with geofence validation."""
    if not check_permission("mark_attendance"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    try:
        data = attendance_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": "validation_error", "message": err.messages}), 400
    
    user_id = data.get("user_id")
    site_id = data.get("site_id")
    latitude = data.get("latitude")
    longitude = data.get("longitude")
    accuracy = data.get("accuracy")
    method = data.get("method", "gps")
    
    # Get the user
    from app.models import User
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "user_not_found", "message": "User not found"}), 404
    
    # Geofence validation
    site = None
    within_geofence = None
    if site_id:
        site = db.session.get(Site, site_id)
        if site and site.latitude is not None and site.longitude is not None:
            # Calculate distance using Haversine formula
            distance = haversine_distance(
                site.latitude, site.longitude, latitude, longitude
            )
            within_geofence = distance <= site.geofence_radius
            
            # If outside geofence, still allow but flag it
            if not within_geofence:
                current_app.logger.warning(
                    f"Attendance outside geofence: user {user_id}, "
                    f"distance {distance:.0f}m, radius {site.geofence_radius}m"
                )
    
    # Determine attendance type based on site assignment
    attendance_type = data.get("attendance_type", "site")
    if site_id:
        # Check if user is assigned to this site
        from app.models import UserSiteAssignment
        assignment = UserSiteAssignment.query.filter(
            UserSiteAssignment.user_id == user_id,
            UserSiteAssignment.site_id == site_id,
            UserSiteAssignment.is_primary == True
        ).first()
        
        if not assignment:
            attendance_type = "other_site"
    
    # Create attendance record
    attendance = Attendance(
        user_id=user_id,
        site_id=site_id,
        attendance_type=attendance_type,
        latitude=latitude,
        longitude=longitude,
        accuracy=accuracy,
        method=method,
        status="present"  # Default to present for check-in
    )
    
    db.session.add(attendance)
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Attendance recorded successfully",
        "attendance": attendance.to_dict(),
        "geofence_valid": within_geofence if site else None
    })


@bp.route("/check-in", methods=["POST"])
@jwt_required()
def check_in():
    """Check in for work - simplified endpoint."""
    return create_attendance()


@bp.route("/check-out", methods=["POST"])
@jwt_required()
def check_out():
    """Check out from work."""
    if not check_permission("mark_attendance"):
        return jsonify({"error": "forbidden", "message": "Access denied"}), 403
    
    # Get current user
    user_id = get_current_user_id()
    if not user_id:
        return jsonify({"error": "user_not_found", "message": "User not identified"}), 404
    
    # Find the most recent present attendance without a check-out
    attendance = Attendance.query.filter(
        Attendance.user_id == user_id,
        Attendance.status == "present",
        Attendance.site_id.isnot(None)
    ).order_by(Attendance.timestamp.desc()).first()
    
    if not attendance:
        return jsonify({"error": "no_active_attendance", "message": "No active attendance record found"}), 404
    
    attendance.status = "left"
    attendance.updated_at = current_app.db.session.query(db.func.now()).scalar()
    db.session.commit()
    
    return jsonify({
        "success": True,
        "message": "Check-out recorded successfully",
        "attendance": attendance.to_dict()
    })


# Helper: app reference for config access
from flask import current_app