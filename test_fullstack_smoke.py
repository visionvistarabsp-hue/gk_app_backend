import pyotp
import uuid

from app import create_app
from app.models import User


def test_health_and_auth_expense_flow(monkeypatch):
    monkeypatch.setattr("app.api.auth.send_otp_email", lambda *args, **kwargs: None)
    monkeypatch.setattr("app.services.mail.send_otp_email", lambda *args, **kwargs: None)
    app = create_app("testing")
    client = app.test_client()

    health = client.get("/health")
    assert health.status_code == 200

    email = f"fullstack-smoke-{uuid.uuid4().hex}@example.com"
    signup = client.post(
        "/api/auth/signup",
        json={"name": "Fullstack Smoke", "email": email, "password": "Password123"},
    )
    assert signup.status_code in (201, 409)

    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "Password123"},
    )
    assert login.status_code == 200

    with app.app_context():
        user = User.query.filter_by(email=email).first()
        assert user is not None
        code = pyotp.TOTP(user.otp_secret, interval=120).now()

    verify = client.post(
        "/api/auth/verify-otp",
        json={"otp_code": code, "user_id": user.id},
    )
    assert verify.status_code == 200
    token = verify.get_json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    expense = client.post(
        "/api/v1/expenses/",
        json={
            "expense_type": "travel",
            "amount": 100,
            "date": "2027-01-02",
            "description": "Smoke test",
        },
        headers=headers,
    )
    assert expense.status_code == 201

    listing = client.get("/api/v1/expenses/", headers=headers)
    assert listing.status_code == 200
    assert listing.get_json()["success"] is True


def test_email_delivery_failure_is_reported(monkeypatch):
    def fail_sending(*args, **kwargs):
        raise RuntimeError("SMTP unavailable")

    monkeypatch.setattr("app.api.auth.send_otp_email", fail_sending)
    monkeypatch.setattr("app.services.mail.send_otp_email", fail_sending)
    app = create_app("testing")
    client = app.test_client()
    email = f"otp-failure-{uuid.uuid4().hex}@example.com"

    signup = client.post(
        "/api/auth/signup",
        json={"name": "OTP Failure", "email": email, "password": "Password123"},
    )
    assert signup.status_code == 201
    assert signup.get_json()["email_sent"] is False
    assert "could not be sent" in signup.get_json()["message"]

    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "Password123"},
    )
    assert login.status_code == 502
    assert login.get_json()["error"] == "otp_email_failed"
