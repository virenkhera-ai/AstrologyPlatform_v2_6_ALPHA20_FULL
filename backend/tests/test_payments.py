from datetime import datetime, timezone, timedelta
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
import pytest
from app.db.base import Base
from app.db.models import User, Plan, Wallet, Subscription, PaymentOrder, CreditLedger
from app.domain.subscriptions import activate_verified_order, expire_due_subscriptions

def setup_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return engine

def test_verified_payment_replaces_old_plan_and_is_idempotent():
    engine = setup_db()
    with Session(engine) as db:
        user = User(phone_e164="+919876500001")
        old_plan = Plan(code="old", display_name="Old", price_paise=19900, paid_credits=200, bonus_credits=0, validity_days=30)
        new_plan = Plan(code="new", display_name="New", price_paise=49900, paid_credits=600, bonus_credits=100, validity_days=30)
        db.add_all([user, old_plan, new_plan]); db.flush()
        old_sub = Subscription(user_id=user.id, plan_id=old_plan.id, status="ACTIVE",
            started_at=datetime.now(timezone.utc)-timedelta(days=1),
            expires_at=datetime.now(timezone.utc)+timedelta(days=29), payment_id="pay_old")
        wallet = Wallet(user_id=user.id, paid_credits=120, bonus_credits=30)
        order = PaymentOrder(user_id=user.id, plan_id=new_plan.id, gateway_order_id="order_new",
            amount_paise=49900, currency="INR", status="CREATED")
        db.add_all([old_sub,wallet,order]); db.flush()
        sub = activate_verified_order(db, order, "pay_new")
        db.commit()
        assert old_sub.status == "REPLACED"
        assert sub.status == "ACTIVE"
        assert wallet.paid_credits == 600 and wallet.bonus_credits == 100
        assert order.status == "PAID"
        same = activate_verified_order(db, order, "pay_new")
        assert same.id == sub.id
        assert len(list(db.scalars(select(CreditLedger)))) == 3

def test_subscription_expiry_zeroes_wallet_and_writes_ledger():
    engine = setup_db()
    with Session(engine) as db:
        user=User(phone_e164="+919876500002")
        plan=Plan(code="exp",display_name="Expired",price_paise=19900,paid_credits=200,bonus_credits=20,validity_days=30)
        db.add_all([user,plan]); db.flush()
        sub=Subscription(user_id=user.id,plan_id=plan.id,status="ACTIVE",
            started_at=datetime.now(timezone.utc)-timedelta(days=31),
            expires_at=datetime.now(timezone.utc)-timedelta(seconds=1),payment_id="pay_exp")
        wallet=Wallet(user_id=user.id,paid_credits=12,bonus_credits=3)
        db.add_all([sub,wallet]); db.commit()
        assert expire_due_subscriptions(db) == 1
        db.commit()
        assert wallet.paid_credits == 0 and wallet.bonus_credits == 0
        assert sub.status == "EXPIRED"
        entry=db.scalar(select(CreditLedger))
        assert entry.paid_delta == -12 and entry.bonus_delta == -3


def test_expired_entitlement_is_committed_before_history_access_denied():
    from fastapi import HTTPException
    from app.main import _active_entitlement
    engine = setup_db()
    with Session(engine) as db:
        user = User(phone_e164="+919876500099")
        plan = Plan(code="old_expired", display_name="Expired", price_paise=19900,
                    paid_credits=200, bonus_credits=20, validity_days=30)
        db.add_all([user, plan]); db.flush()
        sub = Subscription(user_id=user.id, plan_id=plan.id, status="ACTIVE",
            started_at=datetime.now(timezone.utc)-timedelta(days=40),
            expires_at=datetime.now(timezone.utc)-timedelta(seconds=5), payment_id="pay_old_expired")
        wallet = Wallet(user_id=user.id, paid_credits=10, bonus_credits=2)
        db.add_all([sub, wallet]); db.commit()
        with pytest.raises(HTTPException) as exc:
            _active_entitlement(db, user.id)
        assert exc.value.status_code == 402
        db.expire_all()
        refreshed_sub = db.get(Subscription, sub.id)
        refreshed_wallet = db.get(Wallet, user.id)
        assert refreshed_sub.status == "EXPIRED"
        assert refreshed_wallet.paid_credits == 0 and refreshed_wallet.bonus_credits == 0
        ledger = list(db.scalars(select(CreditLedger).where(CreditLedger.user_id == user.id)))
        assert len(ledger) == 1 and ledger[0].event_type == "EXPIRED"
        assert ledger[0].paid_delta == -10 and ledger[0].bonus_delta == -2
