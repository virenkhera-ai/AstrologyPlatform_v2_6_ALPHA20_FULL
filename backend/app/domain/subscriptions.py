from __future__ import annotations
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import Plan, Subscription, Wallet, CreditLedger, PaymentOrder
from app.domain.auth import utcnow

def activate_verified_order(db: Session, order: PaymentOrder, payment_id: str) -> Subscription:
    """Idempotent plan replacement. Call only after gateway signature/payment verification."""
    if order.status == "PAID":
        if order.gateway_payment_id != payment_id:
            raise HTTPException(status_code=409, detail="Order already paid with another payment")
        existing = db.scalar(select(Subscription).where(Subscription.payment_id == payment_id))
        if existing:
            return existing
        raise HTTPException(status_code=409, detail="Paid order is missing its subscription record")
    if order.status not in {"CREATED", "AUTHORIZED"}:
        raise HTTPException(status_code=409, detail="Payment order is not payable")
    plan = db.get(Plan, order.plan_id)
    if not plan or not plan.is_active:
        raise HTTPException(status_code=409, detail="Selected plan is unavailable")
    now = utcnow()
    wallet = db.scalar(select(Wallet).where(Wallet.user_id == order.user_id).with_for_update())
    if wallet is None:
        wallet = Wallet(user_id=order.user_id, paid_credits=0, bonus_credits=0)
        db.add(wallet)
        db.flush()
    active = list(db.scalars(select(Subscription).where(
        Subscription.user_id == order.user_id, Subscription.status == "ACTIVE"
    ).with_for_update()))
    old_total = wallet.paid_credits + wallet.bonus_credits
    for old in active:
        old.status = "REPLACED"
        old.replaced_at = now
        if old_total:
            db.add(CreditLedger(user_id=order.user_id, subscription_id=old.id,
                event_type="PLAN_REPLACED", paid_delta=-wallet.paid_credits,
                bonus_delta=-wallet.bonus_credits,
                description="Old plan and unused credits expired on immediate replacement",
                reference_id=f"replace:{order.gateway_order_id}:{old.id}"))
            old_total = 0
    wallet.paid_credits = plan.paid_credits
    wallet.bonus_credits = order.purchased_bonus_credits if order.purchased_bonus_credits else plan.bonus_credits
    sub = Subscription(user_id=order.user_id, plan_id=plan.id, status="ACTIVE",
        started_at=now, expires_at=now + timedelta(days=plan.validity_days),
        payment_id=payment_id)
    db.add(sub)
    db.flush()
    db.add(CreditLedger(user_id=order.user_id, subscription_id=sub.id,
        event_type="PURCHASE", paid_delta=plan.paid_credits, bonus_delta=0,
        description=f"Verified purchase: {plan.display_name}",
        reference_id=f"purchase:{payment_id}"))
    bonus_credits = order.purchased_bonus_credits if order.purchased_bonus_credits else plan.bonus_credits
    if bonus_credits:
        db.add(CreditLedger(user_id=order.user_id, subscription_id=sub.id,
            event_type="BONUS", paid_delta=0, bonus_delta=bonus_credits,
            description=f"Bonus credits: {plan.display_name} (including applied offer)",
            reference_id=f"bonus:{payment_id}"))
    order.gateway_payment_id = payment_id
    order.status = "PAID"
    order.paid_at = now
    db.flush()
    return sub


def expire_due_subscriptions(db: Session, now=None) -> int:
    """Expire due subscriptions and clear remaining paid/bonus wallet balances."""
    now = now or utcnow()
    due = list(db.scalars(select(Subscription).where(
        Subscription.status == "ACTIVE", Subscription.expires_at <= now
    ).with_for_update()))
    count = 0
    for sub in due:
        sub.status = "EXPIRED"
        wallet = db.scalar(select(Wallet).where(Wallet.user_id == sub.user_id).with_for_update())
        if wallet:
            paid, bonus = wallet.paid_credits, wallet.bonus_credits
            wallet.paid_credits = 0
            wallet.bonus_credits = 0
            if paid or bonus:
                db.add(CreditLedger(user_id=sub.user_id, subscription_id=sub.id,
                    event_type="EXPIRED", paid_delta=-paid, bonus_delta=-bonus,
                    description="Unused credits expired with subscription",
                    reference_id=f"expiry:{sub.id}"))
        count += 1
    return count
