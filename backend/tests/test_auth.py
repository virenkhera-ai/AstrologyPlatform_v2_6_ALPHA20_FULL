import os
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ADMIN_API_KEY"] = "test-admin-key"
os.environ["AUTO_CREATE_SCHEMA"] = "false"
os.environ["AUTH_DEV_OTP"] = "true"
os.environ["OTP_HMAC_SECRET"] = "test-otp-secret-change-in-production"
os.environ["JWT_SECRET"] = "test-jwt-secret-change-in-production"
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db.base import Base
from app.db.session import get_db

test_engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=test_engine)
def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
app.dependency_overrides[get_db] = override_db
client = TestClient(app)

def test_otp_login_creates_user_and_authenticated_profile():
    phone = "+919876543210"
    requested = client.post("/api/v1/auth/request-otp", json={"phone_e164": phone})
    assert requested.status_code == 200
    code = requested.json()["development_otp"]
    verified = client.post("/api/v1/auth/verify-otp", json={"phone_e164": phone, "code": code})
    assert verified.status_code == 200
    token = verified.json()["access_token"]
    me = client.get("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["phone_e164"] == phone
    assert verified.json()["is_new_user"] is True

def test_invalid_otp_does_not_authenticate():
    phone = "+919876543211"
    requested = client.post("/api/v1/auth/request-otp", json={"phone_e164": phone})
    assert requested.status_code == 200
    bad = client.post("/api/v1/auth/verify-otp", json={"phone_e164": phone, "code": "000000"})
    assert bad.status_code == 400

def test_me_requires_bearer_token():
    assert client.get("/api/v1/me").status_code == 401


def test_refresh_token_rotates_and_rejects_reuse():
    phone = "+919876543212"
    req = client.post("/api/v1/auth/request-otp", json={"phone_e164": phone})
    code = req.json()["development_otp"]
    login = client.post("/api/v1/auth/verify-otp", json={"phone_e164": phone, "code": code}).json()
    refreshed = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert refreshed.status_code == 200
    new_refresh = refreshed.json()["refresh_token"]
    assert new_refresh != login["refresh_token"]
    replay = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert replay.status_code == 401
    profile = client.get("/api/v1/me", headers={"Authorization": f"Bearer {refreshed.json()['access_token']}"})
    assert profile.status_code == 200

def test_logout_revokes_access_session():
    phone = "+919876543213"
    req = client.post("/api/v1/auth/request-otp", json={"phone_e164": phone})
    code = req.json()["development_otp"]
    login = client.post("/api/v1/auth/verify-otp", json={"phone_e164": phone, "code": code}).json()
    headers = {"Authorization": f"Bearer {login['access_token']}"}
    logged_out = client.post("/api/v1/auth/logout", headers=headers)
    assert logged_out.status_code == 204
    assert client.get("/api/v1/me", headers=headers).status_code == 401
