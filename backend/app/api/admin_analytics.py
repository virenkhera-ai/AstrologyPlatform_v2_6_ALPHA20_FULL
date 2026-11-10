from __future__ import annotations
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session
from app.api.admin_auth import require_permission
from app.db.models import PaymentOrder, Subscription, User, Conversation, ChatUsage, Consultant, CreditLedger, MarketingEvent, MarketingDelivery, RefundRecord
from app.db.session import get_db

router = APIRouter(prefix="/api/v1/admin/analytics", tags=["admin-analytics"])

def _utc_day(dt):
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.date().isoformat()

@router.get("/business", dependencies=[Depends(require_permission("dashboard.read"))])
def business_analytics(days: int = Query(default=30, ge=7, le=90), db: Session = Depends(get_db)):
    """Revenue and product usage analytics. Revenue is based only on verified PAID orders."""
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=days)
    paid = db.scalars(select(PaymentOrder).where(PaymentOrder.status == "PAID", PaymentOrder.paid_at >= start).order_by(PaymentOrder.paid_at)).all()
    revenue_by_day: dict[str, int] = {}
    for order in paid:
        key = _utc_day(order.paid_at or order.created_at)
        revenue_by_day[key] = revenue_by_day.get(key, 0) + int(order.amount_paise)
    plans = db.execute(select(PaymentOrder.plan_id, func.count(PaymentOrder.id), func.coalesce(func.sum(PaymentOrder.amount_paise), 0)).where(
        PaymentOrder.status == "PAID", PaymentOrder.paid_at >= start).group_by(PaymentOrder.plan_id)).all()
    usage = db.execute(select(ChatUsage.usage_type, func.count(ChatUsage.id), func.coalesce(func.sum(ChatUsage.credits_charged), 0)).where(
        ChatUsage.created_at >= start).group_by(ChatUsage.usage_type)).all()
    consultant_usage = db.execute(select(Consultant.id, Consultant.display_name, func.count(ChatUsage.id), func.coalesce(func.sum(ChatUsage.credits_charged), 0)).join(
        ChatUsage, ChatUsage.consultant_id == Consultant.id).where(ChatUsage.created_at >= start).group_by(Consultant.id, Consultant.display_name).order_by(desc(func.count(ChatUsage.id))).limit(20)).all()
    refunds = db.scalar(select(func.coalesce(func.sum(RefundRecord.amount_paise), 0)).where(RefundRecord.created_at >= start, RefundRecord.status.in_(["PROCESSED", "PROCESSED", "COMPLETED"]))) or 0
    gross = sum(int(x.amount_paise) for x in paid)
    return {
        "period_days": days, "from": start.isoformat(), "to": now.isoformat(),
        "verified_gross_revenue_paise": gross, "recorded_refunds_paise": int(refunds),
        "net_revenue_after_recorded_refunds_paise": max(0, gross-int(refunds)),
        "verified_paid_orders": len(paid),
        "revenue_by_day": [{"date": k, "revenue_paise": v} for k, v in sorted(revenue_by_day.items())],
        "plan_performance": [{"plan_id": int(r[0]), "paid_orders": int(r[1]), "revenue_paise": int(r[2])} for r in plans],
        "ai_usage_by_type": [{"usage_type": str(r[0]), "messages": int(r[1]), "credits_charged": int(r[2])} for r in usage],
        "consultant_usage": [{"consultant_id": int(r[0]), "name": r[1], "messages": int(r[2]), "credits_charged": int(r[3])} for r in consultant_usage],
        "ai_cost_note": "Token/provider cost is not available until provider token-usage telemetry is persisted; message and credit counts are shown instead."
    }

@router.get("/marketing", dependencies=[Depends(require_permission("marketing.manage"))])
def marketing_analytics(days: int = Query(default=30, ge=7, le=90), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc); start = now - timedelta(days=days)
    events = db.scalars(select(MarketingEvent).where(MarketingEvent.received_at >= start)).all()
    counts: dict[str, int] = {}; campaigns: dict[tuple[str,str], dict[str,int]] = {}
    for e in events:
        counts[e.event_name] = counts.get(e.event_name, 0) + 1
        key = (e.source or "(direct)", e.campaign or "(not set)")
        campaigns.setdefault(key, {"events":0,"purchases":0,"purchase_value_paise":0})
        campaigns[key]["events"] += 1
        if e.event_name == "PURCHASE":
            campaigns[key]["purchases"] += 1
            campaigns[key]["purchase_value_paise"] += int(e.value_paise or 0)
    delivery_rows = db.execute(select(MarketingDelivery.status, func.count(MarketingDelivery.id)).where(MarketingDelivery.created_at >= start).group_by(MarketingDelivery.status)).all()
    return {"period_days":days,"event_counts":counts,"campaigns":[{"source":k[0],"campaign":k[1],**v} for k,v in campaigns.items()],
            "delivery_status_counts":{str(r[0]):int(r[1]) for r in delivery_rows},
            "roas_note":"ROAS is not calculated because advertising spend APIs are not connected. Purchase value is verified payment attribution only."}

@router.get("/system-health", dependencies=[Depends(require_permission("dashboard.read"))])
def system_health(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    pending = db.scalar(select(func.count()).select_from(MarketingDelivery).where(MarketingDelivery.status.in_(["PENDING","RETRY"]))) or 0
    dead = db.scalar(select(func.count()).select_from(MarketingDelivery).where(MarketingDelivery.status == "DEAD_LETTER")) or 0
    failed_payments = db.scalar(select(func.count()).select_from(PaymentOrder).where(PaymentOrder.status.in_(["FAILED","CANCELLED"]))) or 0
    expired_subs = db.scalar(select(func.count()).select_from(Subscription).where(Subscription.status == "ACTIVE", Subscription.expires_at <= now)) or 0
    return {"status":"DEGRADED" if dead else "OPERATIONAL", "generated_at":now.isoformat(),
            "marketing_pending_or_retry":int(pending),"marketing_dead_letter":int(dead),
            "failed_or_cancelled_payments":int(failed_payments),"expired_but_active_subscriptions":int(expired_subs),
            "checks":{"database_query":"ok","provider_connectivity":"not_checked","background_worker":"not_verified"}}
