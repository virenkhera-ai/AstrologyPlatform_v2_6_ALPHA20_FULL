import os
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ADMIN_API_KEY"] = "test-admin-key"
os.environ["AUTO_CREATE_SCHEMA"] = "false"
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.base import Base
from app.db.session import get_db
from app.db.models import AdminRole, AdminUser, AdminSession, User, UserSession
from app.api.admin_auth import seed_admin_configuration, _password_hash
from app.domain.auth import issue_access_token, new_session_id

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=__import__('sqlalchemy').pool.StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)
def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
app.dependency_overrides[get_db] = override_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def restore_test_db_override():
    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_db
    yield
    if previous is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = previous

def admin_headers():
    import hashlib, secrets
    from datetime import datetime, timedelta, timezone
    db = TestingSession()
    token = secrets.token_urlsafe(32)
    try:
        seed_admin_configuration(db)
        role = db.query(AdminRole).filter_by(code="SUPER_ADMIN").one()
        admin = db.query(AdminUser).filter_by(email="qa-admin@example.com").first()
        if not admin:
            admin = AdminUser(email="qa-admin@example.com", full_name="QA Admin",
                password_hash=_password_hash("QA-Admin-Strong-Password-2026"), role_id=role.id, is_active=True)
            db.add(admin); db.flush()
        db.add(AdminSession(admin_user_id=admin.id, token_hash=hashlib.sha256(token.encode()).hexdigest(),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1)))
        db.commit()
    finally:
        db.close()
    return {"Authorization": "Bearer " + token}

def test_admin_consultant_rejects_invalid_key():
    payload = {"slug": "invalid", "display_name": "Invalid", "role_label": "Astrologist", "specialization": "Test"}
    response = client.post('/api/v1/admin/consultants', json=payload, headers={"X-Admin-Key": "wrong"})
    assert response.status_code == 401

# The API key dependency reads environment at request time; provide a valid configured key.
def test_consultant_creation_requires_admin_session(monkeypatch):
    headers = admin_headers()
    payload = {
        "slug": "neha-sharma", "display_name": "नेहा शर्मा", "profile_image_url": None,
        "role_label": "Numerologist", "specialization": "अंक ज्योतिष विशेषज्ञ",
        "description": "Numerology consultant", "language_codes": "hi,en",
        "system_instructions": "Explain calculations transparently", "knowledge_config": "{}",
        "model_policy": "balanced", "is_active": True
    }
    response = client.post('/api/v1/admin/consultants', json=payload, headers=headers)
    assert response.status_code == 201, response.text
    # Anonymous discovery must be denied; an authenticated app session may list consultants.
    anonymous = client.get('/api/v1/consultants')
    assert anonymous.status_code == 401
    os.environ["JWT_SECRET"] = "test-user-jwt-secret-for-alpha17"
    db = TestingSession()
    try:
        user = db.query(User).filter_by(phone_e164="+919876543210").first()
        if not user:
            user = User(phone_e164="+919876543210", display_name="QA Mobile User")
            db.add(user); db.flush()
        session_id = new_session_id()
        import hashlib, secrets
        db.add(UserSession(id=session_id, user_id=user.id,
            refresh_token_hash=hashlib.sha256(secrets.token_urlsafe(40).encode()).hexdigest(),
            expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + __import__('datetime').timedelta(hours=1)))
        db.commit()
        token = issue_access_token(user.id, session_id)
    finally:
        db.close()
    public = client.get('/api/v1/consultants', headers={"Authorization": "Bearer " + token})
    assert public.status_code == 200
    assert public.json()[0]['display_name'] == 'नेहा शर्मा'

def test_knowledge_admin_page_and_document_import(monkeypatch):
    headers = admin_headers()
    consultant = {
        "slug": "knowledge-test", "display_name": "Knowledge Test", "role_label": "Astrologist",
        "specialization": "Vedic astrology", "description": "", "language_codes": "hi,en",
        "system_instructions": "", "knowledge_config": "{}", "model_policy": "balanced", "is_active": True
    }
    created = client.post('/api/v1/admin/consultants', json=consultant, headers=headers)
    assert created.status_code == 201, created.text
    consultant_id = created.json()["id"]
    page = client.get('/admin/knowledge')
    assert page.status_code == 200 and 'Upload as draft' in page.text
    content = ("This reference explains the classical principles of planetary dignity, house interpretation, "
               "nakshatra meanings, and the limits of interpretive claims. " * 3).encode()
    response = client.post(
        f'/api/v1/admin/consultants/{consultant_id}/knowledge/import?filename=guide.txt&title=Classical%20Guide&language_code=en',
        content=content, headers={**headers, "Content-Type": "application/octet-stream"}
    )
    assert response.status_code == 201
    assert response.json()["status"] == "DRAFT"
    assert response.json()["source_label"] == "guide.txt"


def test_admin_can_create_offer_and_active_offer_is_listed(monkeypatch):
    from datetime import datetime, timedelta, timezone
    headers = admin_headers()
    plan = client.post("/api/v1/admin/plans", json={
        "code": "offer-plan", "display_name": "Offer Plan", "price_paise": 49900,
        "paid_credits": 600, "bonus_credits": 100, "validity_days": 30, "is_active": True
    }, headers=headers)
    assert plan.status_code == 201, plan.text
    plan_id = plan.json()["id"]
    now = datetime.now(timezone.utc)
    offer = client.post("/api/v1/admin/offers", json={
        "code": "DIWALI26", "title": "Diwali Special", "description": "Limited-time discount",
        "plan_id": plan_id, "discount_percent": 10, "discount_paise": 0,
        "bonus_credits": 50, "starts_at": (now-timedelta(minutes=1)).isoformat(),
        "ends_at": (now+timedelta(days=2)).isoformat(), "is_active": True
    }, headers=headers)
    assert offer.status_code == 201, offer.text
    listed = client.get(f"/api/v1/offers?plan_id={plan_id}")
    assert listed.status_code == 200
    assert listed.json()[0]["code"] == "DIWALI26"
    assert listed.json()[0]["bonus_credits"] == 50


def test_offer_rejects_conflicting_discounts(monkeypatch):
    from datetime import datetime, timedelta, timezone
    headers = admin_headers()
    now = datetime.now(timezone.utc)
    response = client.post("/api/v1/admin/offers", json={
        "code": "BAD_OFFER", "title": "Invalid Offer", "discount_percent": 10,
        "discount_paise": 1000, "bonus_credits": 0,
        "starts_at": (now-timedelta(minutes=1)).isoformat(),
        "ends_at": (now+timedelta(days=1)).isoformat(), "is_active": True
    }, headers=headers)
    assert response.status_code == 422


def test_admin_operations_consultant_activation_and_payment_list(monkeypatch):
    headers = admin_headers()
    payload = {
        "slug": "alpha4-consultant", "display_name": "Alpha Four", "role_label": "Astrologist",
        "specialization": "Vedic Astrology", "description": "Admin managed consultant",
        "language_codes": "hi,en", "system_instructions": "Use verified chart outputs",
        "knowledge_config": "{}", "model_policy": "balanced", "is_active": False
    }
    created = client.post("/api/v1/admin/operations/consultants", json=payload, headers=headers)
    assert created.status_code == 201, created.text
    consultant_id = created.json()["id"]
    activated = client.post(f"/api/v1/admin/operations/consultants/{consultant_id}/activation",
                            json={"is_active": True}, headers=headers)
    assert activated.status_code == 200 and activated.json()["is_active"] is True
    listing = client.get("/api/v1/admin/operations/consultants?active=true", headers=headers)
    assert listing.status_code == 200
    assert any(x["id"] == consultant_id for x in listing.json())
    payments = client.get("/api/v1/admin/operations/payments", headers=headers)
    assert payments.status_code == 200 and "items" in payments.json()


def test_admin_operations_requires_session_and_permission():
    no_auth = client.get("/api/v1/admin/operations/payments")
    assert no_auth.status_code == 401
    headers = admin_headers()
    # Create a limited SUPPORT admin and a session with no payment-read permission.
    import hashlib, secrets
    db = TestingSession()
    try:
        role = db.query(AdminRole).filter_by(code="SUPPORT").one()
        limited = AdminUser(email="support-alpha4@example.com", full_name="Support", 
            password_hash=_password_hash("Support-Strong-Password-2026"), role_id=role.id, is_active=True)
        db.add(limited); db.flush()
        token = secrets.token_urlsafe(32)
        from datetime import datetime, timedelta, timezone
        db.add(AdminSession(admin_user_id=limited.id, token_hash=hashlib.sha256(token.encode()).hexdigest(),
            expires_at=datetime.now(timezone.utc)+timedelta(hours=1)))
        db.commit()
    finally:
        db.close()
    denied = client.get("/api/v1/admin/operations/payments", headers={"Authorization": "Bearer " + token})
    assert denied.status_code == 403

def test_refund_requires_paid_order_and_records_gateway_result(monkeypatch):
    from app.db.models import User, Plan, PaymentOrder, RefundRecord
    import app.api.admin_operations as admin_ops
    headers = admin_headers()
    db = TestingSession()
    try:
        user = User(phone_e164="+919876501234", display_name="Refund QA")
        plan = Plan(code="refund-qa", display_name="Refund QA", price_paise=19900,
                    paid_credits=100, bonus_credits=0, validity_days=30, is_active=True)
        db.add_all([user, plan]); db.flush()
        order = PaymentOrder(user_id=user.id, plan_id=plan.id, gateway_order_id="order_refund_qa",
            gateway_payment_id="pay_refund_qa", amount_paise=19900, currency="INR", status="PAID")
        db.add(order); db.commit(); order_id = order.id
    finally:
        db.close()
    monkeypatch.setattr(admin_ops, "create_razorpay_refund", lambda payment_id, amount, reason:
        {"id": "rfnd_qa_001", "payment_id": payment_id, "amount": amount, "status": "processed"})
    response = client.post(f"/api/v1/admin/operations/payments/{order_id}/refund", headers=headers,
        json={"amount_paise": 5000, "reason": "Customer requested refund"})
    assert response.status_code == 201, response.text
    assert response.json()["gateway_refund_id"] == "rfnd_qa_001"
    with TestingSession() as db:
        record = db.query(RefundRecord).filter_by(gateway_refund_id="rfnd_qa_001").one()
        assert record.amount_paise == 5000 and record.status == "PROCESSED"

def test_marketing_event_ingestion_deduplicates_and_builds_attribution():
    from datetime import datetime, timezone
    payload = {
        "event_id": "qa-event-touch-0001", "event_name": "APP_INSTALL",
        "anonymous_id": "qa-anonymous-0001", "platform": "ANDROID",
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "source": "meta", "medium": "paid_social", "campaign": "launch-test",
        "campaign_id": "cmp-001", "ad_id": "ad-001", "consent_marketing": True,
        "safe_metadata": {"app_version": "0.1.0", "locale": "hi"}
    }
    first = client.post('/api/v1/marketing/events', json=payload)
    assert first.status_code == 202, first.text
    assert first.json()['status'] == 'accepted'
    duplicate = client.post('/api/v1/marketing/events', json=payload)
    assert duplicate.status_code == 202
    assert duplicate.json()['status'] == 'duplicate_ignored'
    headers = admin_headers()
    journey = client.get('/api/v1/admin/marketing/attribution/qa-anonymous-0001', headers=headers)
    assert journey.status_code == 200, journey.text
    assert journey.json()['first_touch']['campaign'] == 'launch-test'


def test_client_cannot_submit_purchase_or_sensitive_marketing_metadata():
    from datetime import datetime, timezone
    base = {
        "event_id": "qa-revenue-event-0001", "event_name": "PURCHASE",
        "anonymous_id": "qa-anonymous-0002", "occurred_at": datetime.now(timezone.utc).isoformat()
    }
    blocked = client.post('/api/v1/marketing/events', json=base)
    assert blocked.status_code == 403
    unsafe = {**base, "event_id": "qa-unsafe-event-0001", "event_name": "FIRST_OPEN",
              "safe_metadata": {"birth_date": "1988-09-01"}}
    rejected = client.post('/api/v1/marketing/events', json=unsafe)
    assert rejected.status_code == 422


def test_marketing_platform_configuration_is_admin_controlled():
    headers = admin_headers()
    response = client.put('/api/v1/admin/marketing/platforms/META', headers=headers,
                          json={"is_enabled": True, "test_mode": True,
                                "event_mapping": {"APP_INSTALL": True, "PURCHASE": True}})
    assert response.status_code == 200, response.text
    assert response.json()['is_enabled'] is True
    assert response.json()['credential_status'] == 'NOT_CONFIGURED'

def test_marketing_event_is_not_stored_without_marketing_consent():
    from datetime import datetime, timezone
    response = client.post('/api/v1/marketing/events', json={
        "event_id": "qa-no-consent-0001", "event_name": "FIRST_OPEN",
        "anonymous_id": "qa-anonymous-no-consent", "occurred_at": datetime.now(timezone.utc).isoformat(),
        "consent_marketing": False, "source": "google", "campaign": "test"
    })
    assert response.status_code == 202
    assert response.json()['status'] == 'skipped_no_marketing_consent'


def test_consultant_discovery_rejects_revoked_customer_session():
    import hashlib, secrets
    from datetime import datetime, timedelta, timezone
    from app.db.models import User, UserSession
    from app.domain.auth import issue_access_token, new_session_id
    os.environ["JWT_SECRET"] = "test-user-jwt-secret-for-alpha17"
    db = TestingSession()
    try:
        user = User(phone_e164="+919876543211", display_name="Revoked Session QA")
        db.add(user); db.flush()
        session_id = new_session_id()
        db.add(UserSession(id=session_id, user_id=user.id,
            refresh_token_hash=hashlib.sha256(secrets.token_urlsafe(40).encode()).hexdigest(),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            revoked_at=datetime.now(timezone.utc)))
        db.commit()
        token = issue_access_token(user.id, session_id)
    finally:
        db.close()
    response = client.get('/api/v1/consultants', headers={"Authorization": "Bearer " + token})
    assert response.status_code == 401
