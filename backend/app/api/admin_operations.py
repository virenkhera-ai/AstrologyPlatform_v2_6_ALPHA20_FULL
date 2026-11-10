from __future__ import annotations
import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, desc, func
from sqlalchemy.orm import Session
from app.api.admin_auth import require_permission
from app.db.models import Consultant, PaymentOrder, User, AdminAuditLog, RefundRecord, WorkerHeartbeat
from app.db.session import get_db
from app.domain.payments import create_razorpay_refund

router = APIRouter(prefix="/api/v1/admin/operations", tags=["admin-operations"])

class ConsultantInput(BaseModel):
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    display_name: str = Field(min_length=2, max_length=120)
    profile_image_url: str | None = Field(default=None, max_length=1000)
    role_label: str = Field(min_length=2, max_length=120)
    specialization: str = Field(min_length=2, max_length=180)
    description: str = Field(default="", max_length=5000)
    language_codes: str = Field(default="hi,en", max_length=120)
    system_instructions: str = Field(default="", max_length=20000)
    knowledge_config: str = Field(default="{}", max_length=20000)
    model_policy: str = Field(default="balanced", max_length=80)
    is_active: bool = False

class RefundInput(BaseModel):
    amount_paise: int | None = Field(default=None, gt=0)
    reason: str = Field(min_length=3, max_length=240)


def _audit(db, admin, action, resource, rid, request, details=None):
    user, role, _ = admin
    db.add(AdminAuditLog(actor=user.email, role_code=role.code, action=action,
        resource_type=resource, resource_id=str(rid) if rid is not None else None,
        outcome="SUCCESS", ip_address=request.client.host if request.client else None,
        details_json=json.dumps(details or {}, separators=(",", ":"))))

@router.get("/consultants", dependencies=[Depends(require_permission("consultants.read"))])
def list_consultants(q: str | None = Query(default=None, max_length=120),
                     active: bool | None = None, db: Session = Depends(get_db)):
    stmt = select(Consultant)
    if q:
        stmt = stmt.where((Consultant.display_name.contains(q)) | (Consultant.specialization.contains(q)))
    if active is not None:
        stmt = stmt.where(Consultant.is_active.is_(active))
    return [{"id": c.id, "slug": c.slug, "display_name": c.display_name,
        "profile_image_url": c.profile_image_url, "role_label": c.role_label,
        "specialization": c.specialization, "description": c.description,
        "language_codes": c.language_codes, "model_policy": c.model_policy,
        "is_active": c.is_active, "updated_at": c.updated_at}
        for c in db.scalars(stmt.order_by(Consultant.id))]

@router.post("/consultants", status_code=201, dependencies=[Depends(require_permission("consultants.manage"))])
def create_consultant(payload: ConsultantInput, request: Request,
                      admin=Depends(require_permission("consultants.manage")), db: Session = Depends(get_db)):
    if db.scalar(select(Consultant).where(Consultant.slug == payload.slug)):
        raise HTTPException(409, "Consultant slug already exists")
    item = Consultant(**payload.model_dump())
    db.add(item); db.flush()
    _audit(db, admin, "CONSULTANT_CREATED", "CONSULTANT", item.id, request, {"slug": item.slug})
    db.commit(); db.refresh(item)
    return {"id": item.id, "slug": item.slug, "display_name": item.display_name, "is_active": item.is_active}

@router.put("/consultants/{consultant_id}", dependencies=[Depends(require_permission("consultants.manage"))])
def update_consultant(consultant_id: int, payload: ConsultantInput, request: Request,
                      admin=Depends(require_permission("consultants.manage")), db: Session = Depends(get_db)):
    item = db.get(Consultant, consultant_id)
    if not item: raise HTTPException(404, "Consultant not found")
    duplicate = db.scalar(select(Consultant).where(Consultant.slug == payload.slug, Consultant.id != consultant_id))
    if duplicate: raise HTTPException(409, "Consultant slug already exists")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    _audit(db, admin, "CONSULTANT_UPDATED", "CONSULTANT", item.id, request, {"slug": item.slug})
    db.commit(); db.refresh(item)
    return {"id": item.id, "slug": item.slug, "display_name": item.display_name, "is_active": item.is_active}

@router.post("/consultants/{consultant_id}/activation", dependencies=[Depends(require_permission("consultants.manage"))])
def set_consultant_activation(consultant_id: int, payload: dict, request: Request,
                              admin=Depends(require_permission("consultants.manage")), db: Session = Depends(get_db)):
    if set(payload) != {"is_active"} or not isinstance(payload["is_active"], bool):
        raise HTTPException(422, "Body must contain boolean is_active")
    item = db.get(Consultant, consultant_id)
    if not item: raise HTTPException(404, "Consultant not found")
    item.is_active = payload["is_active"]
    _audit(db, admin, "CONSULTANT_ACTIVATION_CHANGED", "CONSULTANT", item.id, request, {"is_active": item.is_active})
    db.commit()
    return {"id": item.id, "is_active": item.is_active}

@router.get("/payments", dependencies=[Depends(require_permission("payments.read"))])
def list_payments(status: str | None = None, user_id: int | None = Query(default=None, gt=0),
                  limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0),
                  db: Session = Depends(get_db)):
    stmt = select(PaymentOrder)
    if status: stmt = stmt.where(PaymentOrder.status == status.upper())
    if user_id: stmt = stmt.where(PaymentOrder.user_id == user_id)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.order_by(desc(PaymentOrder.created_at)).offset(offset).limit(limit)).all()
    return {"total": total, "limit": limit, "offset": offset, "items": [
        {"id": p.id, "user_id": p.user_id, "plan_id": p.plan_id, "offer_id": p.offer_id,
         "amount_paise": p.amount_paise, "currency": p.currency, "status": p.status,
         "gateway_order_id": p.gateway_order_id, "gateway_payment_id": p.gateway_payment_id,
         "created_at": p.created_at, "paid_at": p.paid_at} for p in rows]}

@router.get("/refunds", dependencies=[Depends(require_permission("payments.read"))])
def list_refunds(limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    rows = db.scalars(select(RefundRecord).order_by(desc(RefundRecord.created_at)).limit(limit)).all()
    return [{"id": r.id, "payment_order_id": r.payment_order_id, "gateway_refund_id": r.gateway_refund_id,
        "amount_paise": r.amount_paise, "status": r.status, "reason": r.reason, "created_at": r.created_at}
        for r in rows]

@router.post("/payments/{payment_order_id}/refund", status_code=201,
             dependencies=[Depends(require_permission("payments.refund"))])
def refund_payment(payment_order_id: int, payload: RefundInput, request: Request,
                   admin=Depends(require_permission("payments.refund")), db: Session = Depends(get_db)):
    order = db.get(PaymentOrder, payment_order_id)
    if not order: raise HTTPException(404, "Payment order not found")
    if order.status != "PAID" or not order.gateway_payment_id:
        raise HTTPException(409, "Only verified captured payments can be refunded")
    existing = db.scalar(select(RefundRecord).where(RefundRecord.payment_order_id == order.id,
        RefundRecord.status.in_(["PENDING", "PROCESSED"])))
    if existing: raise HTTPException(409, "A refund is already recorded for this payment")
    amount = payload.amount_paise or order.amount_paise
    if amount > order.amount_paise: raise HTTPException(422, "Refund cannot exceed captured amount")
    # External gateway call happens before local record creation; reconciliation is required
    # if the network outcome is ambiguous.
    gateway = create_razorpay_refund(order.gateway_payment_id, amount, payload.reason)
    record = RefundRecord(payment_order_id=order.id, gateway_refund_id=gateway["id"],
        amount_paise=amount, status=str(gateway.get("status", "PENDING")).upper(), reason=payload.reason)
    db.add(record)
    _audit(db, admin, "PAYMENT_REFUND_REQUESTED", "PAYMENT_ORDER", order.id, request,
        {"amount_paise": amount, "gateway_refund_id": gateway["id"]})
    db.commit(); db.refresh(record)
    return {"id": record.id, "gateway_refund_id": record.gateway_refund_id,
        "amount_paise": record.amount_paise, "status": record.status}

@router.get("/dashboard", dependencies=[Depends(require_permission("dashboard.read"))])
def dashboard_summary(db: Session = Depends(get_db)):
    """Operational summary; revenue counts verified PAID orders only."""
    from datetime import datetime, timezone, timedelta
    from app.db.models import Subscription, Conversation
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    total_users = db.scalar(select(func.count()).select_from(User)) or 0
    active_subs = db.scalar(select(func.count()).select_from(Subscription).where(
        Subscription.status == "ACTIVE", Subscription.expires_at > now)) or 0
    consultations = db.scalar(select(func.count()).select_from(Conversation)) or 0
    revenue_paise = db.scalar(select(func.coalesce(func.sum(PaymentOrder.amount_paise), 0)).where(
        PaymentOrder.status == "PAID")) or 0
    today_revenue_paise = db.scalar(select(func.coalesce(func.sum(PaymentOrder.amount_paise), 0)).where(
        PaymentOrder.status == "PAID", PaymentOrder.paid_at >= today_start)) or 0
    today_new_users = db.scalar(select(func.count()).select_from(User).where(User.created_at >= today_start)) or 0
    return {"total_users": total_users, "active_subscriptions": active_subs,
        "consultations": consultations, "revenue_paise": int(revenue_paise),
        "today_revenue_paise": int(today_revenue_paise), "today_new_users": today_new_users,
        "generated_at": now.isoformat(), "revenue_definition": "Verified PAID payment orders only"}

@router.get("/audit-logs", dependencies=[Depends(require_permission("audit.read"))])
def audit_logs(limit: int = Query(default=100, ge=1, le=300),
               offset: int = Query(default=0, ge=0), db: Session = Depends(get_db)):
    rows = db.scalars(select(AdminAuditLog).order_by(desc(AdminAuditLog.created_at)).offset(offset).limit(limit)).all()
    return [{"id": x.id, "actor": x.actor, "role_code": x.role_code, "action": x.action,
        "resource_type": x.resource_type, "resource_id": x.resource_id, "outcome": x.outcome,
        "ip_address": x.ip_address, "created_at": x.created_at} for x in rows]


@router.get("/workers", dependencies=[Depends(require_permission("workers.read"))])
def worker_status(db: Session = Depends(get_db)):
    """Report worker heartbeat freshness; does not claim a worker is healthy without a recent heartbeat."""
    from datetime import timedelta
    now = datetime.now(timezone.utc)
    rows = db.scalars(select(WorkerHeartbeat).order_by(WorkerHeartbeat.worker_name)).all()
    result = []
    for row in rows:
        seen = row.last_seen_at.replace(tzinfo=timezone.utc) if row.last_seen_at.tzinfo is None else row.last_seen_at
        age = max(0, int((now - seen).total_seconds()))
        result.append({
            "worker_name": row.worker_name,
            "status": "ONLINE" if age <= 90 else "STALE",
            "last_seen_at": row.last_seen_at.isoformat(),
            "seconds_since_heartbeat": age,
            "last_batch_at": row.last_batch_at.isoformat() if row.last_batch_at else None,
            "last_processed": row.last_processed,
            "last_error_code": row.last_error_code,
        })
    return {"workers": result, "generated_at": now.isoformat(),
            "note": "ONLINE means a heartbeat was recorded within 90 seconds; it is not a guarantee of provider connectivity."}
