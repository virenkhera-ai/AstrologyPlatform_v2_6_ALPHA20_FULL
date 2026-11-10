from datetime import datetime, timezone
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.db.base import Base
from app.db.models import (User, Plan, PaymentOrder, MarketingEvent, MarketingPlatformConfig,
                           MarketingDelivery, AttributionTouch)
from app.domain.marketing_delivery import dispatch_event


def db_engine():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return engine


def test_chatgpt_marketing_is_attribution_only_not_fake_api_dispatch():
    status, code, error = dispatch_event("CHATGPT", {"event_id": "purch_12345678",
        "event_name": "PURCHASE", "anonymous_id": "anon_12345678",
        "occurred_at": datetime.now(timezone.utc), "value_paise": 19900, "currency": "INR"})
    assert status == "ATTRIBUTION_ONLY" and code is None
    assert error == "NO_PUBLIC_CONVERSION_API_CONFIGURED"


def test_provider_missing_credentials_is_blocked_not_sent(monkeypatch):
    monkeypatch.delenv("META_PIXEL_ID", raising=False)
    monkeypatch.delenv("META_CAPI_ACCESS_TOKEN", raising=False)
    status, code, error = dispatch_event("META", {"event_id": "purch_12345678",
        "event_name": "PURCHASE", "anonymous_id": "anon_12345678",
        "occurred_at": datetime.now(timezone.utc), "value_paise": 19900, "currency": "INR"})
    assert status == "BLOCKED" and code is None and error == "META_CREDENTIALS_MISSING"


def test_verified_purchase_outbox_is_created_only_with_marketing_consent():
    from app.main import enqueue_verified_purchase_marketing_event
    engine = db_engine()
    with Session(engine) as db:
        user = User(phone_e164="+919876543210")
        plan = Plan(code="marketing", display_name="Marketing", price_paise=19900,
                    paid_credits=200, bonus_credits=0, validity_days=30)
        db.add_all([user, plan]); db.flush()
        order = PaymentOrder(user_id=user.id, plan_id=plan.id, gateway_order_id="order_marketing",
                             amount_paise=19900, currency="INR", status="PAID")
        db.add(order)
        db.add(MarketingEvent(event_id="touch_consent_123", event_name="FIRST_OPEN",
            anonymous_id="anon_12345678", user_id=user.id, platform="ANDROID",
            occurred_at=datetime.now(timezone.utc), consent_marketing=True,
            source="google", campaign="brand"))
        db.add(MarketingPlatformConfig(platform="META", is_enabled=True, test_mode=False,
                                       event_mapping_json='{"PURCHASE":true}'))
        db.flush()
        enqueue_verified_purchase_marketing_event(db, order, "pay_marketing_123")
        db.commit()
        purchase = db.scalar(select(MarketingEvent).where(MarketingEvent.event_name == "PURCHASE"))
        delivery = db.scalar(select(MarketingDelivery))
        touch = db.scalar(select(AttributionTouch).where(AttributionTouch.event_name == "PURCHASE"))
        assert purchase and purchase.value_paise == 19900 and purchase.anonymous_id == "anon_12345678"
        assert delivery and delivery.platform == "META" and delivery.status == "PENDING"
        assert touch and touch.campaign == "brand"
        enqueue_verified_purchase_marketing_event(db, order, "pay_marketing_123")
        db.commit()
        assert len(list(db.scalars(select(MarketingEvent).where(MarketingEvent.event_name == "PURCHASE")))) == 1


def test_verified_purchase_is_not_emitted_without_consent():
    from app.main import enqueue_verified_purchase_marketing_event
    engine = db_engine()
    with Session(engine) as db:
        user = User(phone_e164="+919876543211")
        plan = Plan(code="no_consent", display_name="No consent", price_paise=19900,
                    paid_credits=200, bonus_credits=0, validity_days=30)
        db.add_all([user, plan]); db.flush()
        order = PaymentOrder(user_id=user.id, plan_id=plan.id, gateway_order_id="order_no_consent",
                             amount_paise=19900, currency="INR", status="PAID")
        db.add(order); db.commit()
        enqueue_verified_purchase_marketing_event(db, order, "pay_no_consent")
        db.commit()
        assert db.scalar(select(MarketingEvent).where(MarketingEvent.event_name == "PURCHASE")) is None
        assert db.scalar(select(MarketingDelivery)) is None
