from __future__ import annotations
import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session
from app.api.admin_auth import require_permission
from app.db.models import User, Plan, PromotionalOffer, Wallet, CreditLedger, Subscription, PaymentOrder, AdminAuditLog
from app.db.session import get_db

router = APIRouter(prefix="/api/v1/admin/management", tags=["admin-management"])

class PlanInput(BaseModel):
    code: str = Field(min_length=2, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    display_name: str = Field(min_length=2, max_length=100)
    price_paise: int = Field(gt=0, le=100_000_000)
    paid_credits: int = Field(gt=0, le=10_000_000)
    bonus_credits: int = Field(default=0, ge=0, le=10_000_000)
    validity_days: int = Field(default=30, ge=1, le=366)
    is_active: bool = True

class OfferInput(BaseModel):
    code: str = Field(min_length=2, max_length=40, pattern=r"^[A-Z0-9_-]+$")
    title: str = Field(min_length=3, max_length=140)
    description: str = Field(default="", max_length=500)
    plan_id: int | None = Field(default=None, gt=0)
    discount_percent: int = Field(default=0, ge=0, le=100)
    discount_paise: int = Field(default=0, ge=0)
    bonus_credits: int = Field(default=0, ge=0)
    starts_at: datetime
    ends_at: datetime
    is_active: bool = True

    @model_validator(mode="after")
    def validate_offer(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("Offer end must be after start")
        if self.discount_percent and self.discount_paise:
            raise ValueError("Use either percentage or fixed discount")
        if not (self.discount_percent or self.discount_paise or self.bonus_credits):
            raise ValueError("Offer must provide a discount or bonus credits")
        return self

def _audit(db: Session, admin, action: str, resource: str, resource_id: str | None, request: Request, details: dict | None = None):
    user, role, _ = admin
    db.add(AdminAuditLog(actor=user.email, role_code=role.code, action=action,
        resource_type=resource, resource_id=resource_id, outcome="SUCCESS",
        ip_address=request.client.host if request.client else None,
        details_json=json.dumps(details or {}, separators=(",", ":"))))

def _plan_dict(p: Plan):
    return {"id":p.id,"code":p.code,"display_name":p.display_name,"price_paise":p.price_paise,
            "paid_credits":p.paid_credits,"bonus_credits":p.bonus_credits,"validity_days":p.validity_days,
            "is_active":p.is_active,"created_at":p.created_at}

def _offer_dict(o: PromotionalOffer):
    return {"id":o.id,"code":o.code,"title":o.title,"description":o.description,"plan_id":o.plan_id,
            "discount_percent":o.discount_percent,"discount_paise":o.discount_paise,"bonus_credits":o.bonus_credits,
            "starts_at":o.starts_at,"ends_at":o.ends_at,"is_active":o.is_active,"created_at":o.created_at}

@router.get("/customers", dependencies=[Depends(require_permission("customers.read"))])
def customers(q: str | None = Query(default=None, max_length=120), active: bool | None = None,
              limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0),
              db: Session = Depends(get_db)):
    stmt = select(User)
    if q:
        stmt = stmt.where((User.phone_e164.contains(q)) | (User.display_name.contains(q)))
    if active is not None:
        stmt = stmt.where(User.is_active.is_(active))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = list(db.scalars(stmt.order_by(desc(User.created_at)).offset(offset).limit(limit)))
    result=[]
    for u in rows:
        w=db.get(Wallet,u.id)
        sub=db.scalar(select(Subscription).where(Subscription.user_id==u.id).order_by(desc(Subscription.started_at)).limit(1))
        result.append({"id":u.id,"phone_e164":u.phone_e164,"display_name":u.display_name,
            "preferred_language":u.preferred_language,"is_active":u.is_active,"created_at":u.created_at,
            "paid_credits":w.paid_credits if w else 0,"bonus_credits":w.bonus_credits if w else 0,
            "subscription_status":sub.status if sub else None,"subscription_expires_at":sub.expires_at if sub else None})
    return {"total":total,"limit":limit,"offset":offset,"items":result}

@router.get("/customers/{user_id}", dependencies=[Depends(require_permission("customers.read"))])
def customer_detail(user_id: int, db: Session = Depends(get_db)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,"Customer not found")
    w=db.get(Wallet,user_id)
    subs=list(db.scalars(select(Subscription).where(Subscription.user_id==user_id).order_by(desc(Subscription.started_at)).limit(50)))
    ledger=list(db.scalars(select(CreditLedger).where(CreditLedger.user_id==user_id).order_by(desc(CreditLedger.created_at)).limit(100)))
    payments=list(db.scalars(select(PaymentOrder).where(PaymentOrder.user_id==user_id).order_by(desc(PaymentOrder.created_at)).limit(50)))
    return {"customer":{"id":u.id,"phone_e164":u.phone_e164,"display_name":u.display_name,"preferred_language":u.preferred_language,"is_active":u.is_active,"created_at":u.created_at},
        "wallet":{"paid_credits":w.paid_credits if w else 0,"bonus_credits":w.bonus_credits if w else 0},
        "subscriptions":[{"id":s.id,"plan_id":s.plan_id,"status":s.status,"started_at":s.started_at,"expires_at":s.expires_at,"replaced_at":s.replaced_at} for s in subs],
        "credit_ledger":[{"id":x.id,"event_type":x.event_type,"paid_delta":x.paid_delta,"bonus_delta":x.bonus_delta,"description":x.description,"reference_id":x.reference_id,"created_at":x.created_at} for x in ledger],
        "payments":[{"id":p.id,"plan_id":p.plan_id,"amount_paise":p.amount_paise,"currency":p.currency,"status":p.status,"gateway_order_id":p.gateway_order_id,"gateway_payment_id":p.gateway_payment_id,"created_at":p.created_at,"paid_at":p.paid_at} for p in payments]}

@router.post("/customers/{user_id}/status", dependencies=[Depends(require_permission("customers.support"))])
def set_customer_status(user_id: int, payload: dict, request: Request, admin=Depends(require_permission("customers.support")), db: Session=Depends(get_db)):
    if set(payload.keys()) != {"is_active"} or not isinstance(payload["is_active"], bool):
        raise HTTPException(422,"Body must contain boolean is_active")
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,"Customer not found")
    u.is_active=payload["is_active"]
    _audit(db,admin,"CUSTOMER_STATUS_CHANGED","CUSTOMER",str(user_id),request,{"is_active":u.is_active})
    db.commit()
    return {"id":u.id,"is_active":u.is_active}

@router.get("/plans", dependencies=[Depends(require_permission("plans.read"))])
def admin_plans(db: Session=Depends(get_db)):
    return [_plan_dict(x) for x in db.scalars(select(Plan).order_by(Plan.price_paise))]

@router.post("/plans", status_code=201, dependencies=[Depends(require_permission("plans.manage"))])
def create_plan(payload: PlanInput, request: Request, admin=Depends(require_permission("plans.manage")), db: Session=Depends(get_db)):
    if db.scalar(select(Plan).where(Plan.code==payload.code)): raise HTTPException(409,"Plan code already exists")
    item=Plan(**payload.model_dump()); db.add(item); db.flush()
    _audit(db,admin,"PLAN_CREATED","PLAN",str(item.id),request,{"code":item.code})
    db.commit(); db.refresh(item); return _plan_dict(item)

@router.put("/plans/{plan_id}", dependencies=[Depends(require_permission("plans.manage"))])
def update_plan(plan_id: int, payload: PlanInput, request: Request, admin=Depends(require_permission("plans.manage")), db: Session=Depends(get_db)):
    item=db.get(Plan,plan_id)
    if not item: raise HTTPException(404,"Plan not found")
    dup=db.scalar(select(Plan).where(Plan.code==payload.code,Plan.id!=plan_id))
    if dup: raise HTTPException(409,"Plan code already exists")
    for k,v in payload.model_dump().items(): setattr(item,k,v)
    _audit(db,admin,"PLAN_UPDATED","PLAN",str(item.id),request,{"code":item.code})
    db.commit(); db.refresh(item); return _plan_dict(item)

@router.get("/offers", dependencies=[Depends(require_permission("offers.read"))])
def admin_offers(db: Session=Depends(get_db)):
    return [_offer_dict(x) for x in db.scalars(select(PromotionalOffer).order_by(desc(PromotionalOffer.starts_at)))]

@router.post("/offers", status_code=201, dependencies=[Depends(require_permission("offers.manage"))])
def create_offer(payload: OfferInput, request: Request, admin=Depends(require_permission("offers.manage")), db: Session=Depends(get_db)):
    if db.scalar(select(PromotionalOffer).where(PromotionalOffer.code==payload.code)): raise HTTPException(409,"Offer code already exists")
    if payload.plan_id and not db.get(Plan,payload.plan_id): raise HTTPException(404,"Plan not found")
    item=PromotionalOffer(**payload.model_dump()); db.add(item); db.flush()
    _audit(db,admin,"OFFER_CREATED","OFFER",str(item.id),request,{"code":item.code})
    db.commit(); db.refresh(item); return _offer_dict(item)

@router.put("/offers/{offer_id}", dependencies=[Depends(require_permission("offers.manage"))])
def update_offer(offer_id: int, payload: OfferInput, request: Request, admin=Depends(require_permission("offers.manage")), db: Session=Depends(get_db)):
    item=db.get(PromotionalOffer,offer_id)
    if not item: raise HTTPException(404,"Offer not found")
    dup=db.scalar(select(PromotionalOffer).where(PromotionalOffer.code==payload.code,PromotionalOffer.id!=offer_id))
    if dup: raise HTTPException(409,"Offer code already exists")
    if payload.plan_id and not db.get(Plan,payload.plan_id): raise HTTPException(404,"Plan not found")
    for k,v in payload.model_dump().items(): setattr(item,k,v)
    _audit(db,admin,"OFFER_UPDATED","OFFER",str(item.id),request,{"code":item.code})
    db.commit(); db.refresh(item); return _offer_dict(item)
