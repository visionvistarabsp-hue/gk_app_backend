from flask import Blueprint

bp = Blueprint("v1", __name__, url_prefix="/api/v1")

# Health check endpoint
@bp.get("/health")
def health():
    return {"status": "ok", "message": "GK Construction CRM API v1 is running"}, 200