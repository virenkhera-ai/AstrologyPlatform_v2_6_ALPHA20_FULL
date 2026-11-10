from __future__ import annotations
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, desc, func
from sqlalchemy.orm import Session
from app.api.admin_auth import require_permission, get_admin
from app.api.dependencies import current_user
from app.db.models import SupportTicket, SupportTicketMessage, User, AdminAuditLog, AIProviderUsage
from app.db.session import get_db

router = APIRouter(tags=["support-and-ai-usage"])

class TicketCreate(BaseModel):
    subject: str = Field(min_length=4, max_length=180)
    category: str = Field(default="GENERAL", pattern="^(GENERAL|PAYMENT|SUBSCRIPTION|TECHNICAL|ACCOUNT)$")
    message: str = Field(min_length=5, max_length=5000)

class TicketReply(BaseModel):
    message: str = Field(min_length=1, max_length=5000)

class TicketUpdate(BaseModel):
    status: str = Field(pattern="^(OPEN|IN_PROGRESS|WAITING_USER|RESOLVED|CLOSED)$")
    priority: str = Field(default="NORMAL", pattern="^(LOW|NORMAL|HIGH|URGENT)$")

@router.post("/api/v1/me/support/tickets", status_code=201)
def create_ticket(payload: TicketCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticket = SupportTicket(user_id=user.id, subject=payload.subject, category=payload.category)
    db.add(ticket); db.flush()
    db.add(SupportTicketMessage(ticket_id=ticket.id, author_type="USER", author_id=str(user.id), body=payload.message))
    db.commit(); db.refresh(ticket)
    return {"id":ticket.id,"subject":ticket.subject,"category":ticket.category,"status":ticket.status,"created_at":ticket.created_at}

@router.get("/api/v1/me/support/tickets")
def my_tickets(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(SupportTicket).where(SupportTicket.user_id==user.id).order_by(desc(SupportTicket.updated_at))).all()
    return [{"id":t.id,"subject":t.subject,"category":t.category,"status":t.status,"priority":t.priority,"updated_at":t.updated_at} for t in rows]

@router.get("/api/v1/me/support/tickets/{ticket_id}")
def my_ticket_detail(ticket_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    t = db.get(SupportTicket,ticket_id)
    if not t or t.user_id != user.id: raise HTTPException(404,"Ticket not found")
    msgs = db.scalars(select(SupportTicketMessage).where(SupportTicketMessage.ticket_id==t.id).order_by(SupportTicketMessage.created_at)).all()
    return {"id":t.id,"subject":t.subject,"category":t.category,"status":t.status,"priority":t.priority,"messages":[{"author_type":m.author_type,"body":m.body,"created_at":m.created_at} for m in msgs]}

@router.get("/api/v1/admin/support/tickets", dependencies=[Depends(require_permission("customers.support"))])
def admin_tickets(status: str | None = None, db: Session = Depends(get_db)):
    q=select(SupportTicket).order_by(desc(SupportTicket.updated_at))
    if status: q=q.where(SupportTicket.status==status.upper())
    rows=db.scalars(q.limit(300)).all()
    return [{"id":t.id,"user_id":t.user_id,"subject":t.subject,"category":t.category,"status":t.status,"priority":t.priority,"created_at":t.created_at,"updated_at":t.updated_at} for t in rows]

@router.get("/api/v1/admin/support/tickets/{ticket_id}", dependencies=[Depends(require_permission("customers.support"))])
def admin_ticket_detail(ticket_id:int, db:Session=Depends(get_db)):
    t=db.get(SupportTicket,ticket_id)
    if not t: raise HTTPException(404,"Ticket not found")
    msgs=db.scalars(select(SupportTicketMessage).where(SupportTicketMessage.ticket_id==t.id).order_by(SupportTicketMessage.created_at)).all()
    return {"id":t.id,"user_id":t.user_id,"subject":t.subject,"category":t.category,"status":t.status,"priority":t.priority,"messages":[{"author_type":m.author_type,"author_id":m.author_id,"body":m.body,"created_at":m.created_at} for m in msgs]}

@router.post("/api/v1/admin/support/tickets/{ticket_id}/reply", status_code=201, dependencies=[Depends(require_permission("customers.support"))])
def admin_reply(ticket_id:int,payload:TicketReply,request:Request,admin=Depends(get_admin),db:Session=Depends(get_db)):
    actor,role,_=admin; t=db.get(SupportTicket,ticket_id)
    if not t: raise HTTPException(404,"Ticket not found")
    db.add(SupportTicketMessage(ticket_id=t.id,author_type="ADMIN",author_id=str(actor.id),body=payload.message))
    t.status="WAITING_USER"; t.updated_at=datetime.now(timezone.utc)
    db.add(AdminAuditLog(actor=actor.email,role_code=role.code,action="SUPPORT_TICKET_REPLIED",resource_type="SUPPORT_TICKET",resource_id=str(t.id),outcome="SUCCESS",details_json="{}"))
    db.commit(); return {"status":"reply_added","ticket_id":t.id}

@router.patch("/api/v1/admin/support/tickets/{ticket_id}", dependencies=[Depends(require_permission("customers.support"))])
def update_ticket(ticket_id:int,payload:TicketUpdate,admin=Depends(get_admin),db:Session=Depends(get_db)):
    actor,role,_=admin; t=db.get(SupportTicket,ticket_id)
    if not t: raise HTTPException(404,"Ticket not found")
    t.status=payload.status; t.priority=payload.priority; t.updated_at=datetime.now(timezone.utc)
    db.add(AdminAuditLog(actor=actor.email,role_code=role.code,action="SUPPORT_TICKET_UPDATED",resource_type="SUPPORT_TICKET",resource_id=str(t.id),outcome="SUCCESS",details_json="{}"))
    db.commit(); return {"id":t.id,"status":t.status,"priority":t.priority}

@router.get("/api/v1/admin/analytics/ai-provider-usage", dependencies=[Depends(require_permission("dashboard.read"))])
def ai_provider_usage(days:int=30,db:Session=Depends(get_db)):
    from datetime import timedelta
    start=datetime.now(timezone.utc)-timedelta(days=max(1,min(days,90)))
    rows=db.execute(select(AIProviderUsage.provider,AIProviderUsage.model,func.count(AIProviderUsage.id),func.sum(AIProviderUsage.input_tokens),func.sum(AIProviderUsage.output_tokens),func.sum(AIProviderUsage.total_tokens),func.sum(AIProviderUsage.estimated_cost_microusd)).where(AIProviderUsage.created_at>=start).group_by(AIProviderUsage.provider,AIProviderUsage.model)).all()
    return {"period_days":days,"items":[{"provider":r[0],"model":r[1],"requests":int(r[2] or 0),"input_tokens":int(r[3] or 0),"output_tokens":int(r[4] or 0),"total_tokens":int(r[5] or 0),"estimated_cost_microusd":int(r[6]) if r[6] is not None else None} for r in rows],"cost_note":"Costs are estimates only when provider-specific rates are configured; missing cost values are not treated as zero."}
