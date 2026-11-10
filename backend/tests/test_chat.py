import os
os.environ.setdefault("JWT_SECRET", "test-jwt-secret-change-in-production")
os.environ.setdefault("OTP_HMAC_SECRET", "test-otp-secret-change-in-production")
os.environ.setdefault("ADMIN_API_KEY", "test-admin-key")
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db.base import Base
from app.db.models import User, Consultant, Plan, Subscription, Wallet
from app.db.session import get_db
from app.main import app
import app.main as main_module

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
Base.metadata.create_all(bind=engine)
def override_db():
    db=TestingSession()
    try: yield db
    finally: db.close()
app.dependency_overrides[get_db]=override_db
client=TestClient(app)

def login_user(phone):
    from app.db.models import UserSession
    from app.domain.auth import new_session_id, generate_refresh_token, hash_refresh_token, issue_access_token, utcnow
    with TestingSession() as db:
        user=db.query(User).filter_by(phone_e164=phone).first()
        if not user:
            user=User(phone_e164=phone); db.add(user); db.flush()
        sid=new_session_id(); rt=generate_refresh_token()
        db.add(UserSession(id=sid,user_id=user.id,refresh_token_hash=hash_refresh_token(rt),
            expires_at=utcnow()+timedelta(days=2)))
        db.commit()
        return issue_access_token(user.id,sid),user.id

def test_chat_debits_credit_and_history_is_consultant_scoped(monkeypatch):
    phone="+919876500111"
    token, uid=login_user(phone)
    with TestingSession() as db:
        plan=Plan(code="chat-plan",display_name="Chat",price_paise=19900,paid_credits=20,bonus_credits=5,validity_days=30)
        consultant=Consultant(slug="astro-one",display_name="Asha",role_label="Astrologist",
            specialization="Career",is_active=True)
        db.add_all([plan,consultant]); db.flush()
        db.add_all([Subscription(user_id=uid,plan_id=plan.id,status="ACTIVE",
            started_at=datetime.now(timezone.utc)-timedelta(minutes=1),
            expires_at=datetime.now(timezone.utc)+timedelta(days=29),payment_id="chat-test-payment"),
            Wallet(user_id=uid,paid_credits=20,bonus_credits=5)])
        db.commit()
        cid=consultant.id
    monkeypatch.setattr(main_module,"generate_reply",lambda **kwargs:"Test AI reply")
    headers={"Authorization":f"Bearer {token}"}
    response=client.post("/api/v1/me/chat/messages",headers=headers,json={
        "consultant_id":cid,"message":"Mera career kaisa rahega?","language":"hi"})
    assert response.status_code==200, response.text
    body=response.json()
    assert body["credits_charged"]==1
    assert body["bonus_credits"]==4 and body["paid_credits"]==20
    history=client.get(f"/api/v1/me/chat/conversations/{body['conversation_id']}/messages",headers=headers)
    assert history.status_code==200 and len(history.json())==2

def test_history_is_locked_without_active_entitlement():
    token,uid=login_user("+919876500112")
    response=client.get("/api/v1/me/chat/conversations",headers={"Authorization":f"Bearer {token}"})
    assert response.status_code==402


def test_ai_failure_does_not_debit_wallet(monkeypatch):
    token, uid=login_user("+919876500113")
    with TestingSession() as db:
        plan=Plan(code="fail-plan",display_name="Fail",price_paise=19900,paid_credits=10,bonus_credits=0,validity_days=30)
        consultant=Consultant(slug="astro-fail",display_name="Test",role_label="Astrologist",specialization="Test",is_active=True)
        db.add_all([plan,consultant]); db.flush()
        db.add_all([Subscription(user_id=uid,plan_id=plan.id,status="ACTIVE",
            started_at=datetime.now(timezone.utc)-timedelta(minutes=1),
            expires_at=datetime.now(timezone.utc)+timedelta(days=10),payment_id="fail-chat-payment"),
            Wallet(user_id=uid,paid_credits=10,bonus_credits=0)])
        db.commit(); cid=consultant.id
    def fail(**kwargs):
        from fastapi import HTTPException
        raise HTTPException(status_code=502,detail="simulated AI outage")
    monkeypatch.setattr(main_module,"generate_reply",fail)
    resp=client.post("/api/v1/me/chat/messages",
        headers={"Authorization":f"Bearer {token}"},
        json={"consultant_id":cid,"message":"Test","language":"en"})
    assert resp.status_code==502
    with TestingSession() as db:
        wallet=db.get(Wallet,uid)
        assert wallet.paid_credits==10


def test_birth_profile_save_and_numerology_endpoint():
    token,uid=login_user("+919876500114")
    headers={"Authorization":f"Bearer {token}"}
    saved=client.put("/api/v1/me/birth-profile",headers=headers,json={
        "full_name":"Test User","birth_date":"1988-09-01",
        "birth_time":"12:30:00","birth_time_accuracy":"exact",
        "birth_place":"Jind, Haryana","latitude":29.32,"longitude":76.31,
        "timezone_name":"Asia/Kolkata"})
    assert saved.status_code==200, saved.text
    nums=client.get("/api/v1/me/numerology",headers=headers)
    assert nums.status_code==200
    assert nums.json()["life_path_root"]==9
    assert nums.json()["name_numbers"]["compound_number"]==32 # TEST USER Chaldean
