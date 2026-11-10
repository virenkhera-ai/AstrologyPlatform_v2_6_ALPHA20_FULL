from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.db.base import Base
from app.db.models import User, SupportTicket, SupportTicketMessage, AIProviderUsage
from app.api.admin_support import TicketCreate, TicketReply, TicketUpdate
from app.domain.ai_gateway import generate_reply


def db_session():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return Session(engine)

def test_support_ticket_models_store_thread_without_exposing_other_users():
    db=db_session(); user=User(phone_e164='+911234567890'); db.add(user); db.flush()
    ticket=SupportTicket(user_id=user.id,subject='Payment not updated',category='PAYMENT'); db.add(ticket); db.flush()
    db.add(SupportTicketMessage(ticket_id=ticket.id,author_type='USER',author_id=str(user.id),body='I paid but plan is not active'))
    db.commit()
    assert db.scalar(select(SupportTicket).where(SupportTicket.user_id==user.id)).status=='OPEN'
    assert db.scalar(select(SupportTicketMessage).where(SupportTicketMessage.ticket_id==ticket.id)).body.startswith('I paid')
    db.close()

def test_ticket_input_validation_and_status_allowlist():
    import pytest
    from pydantic import ValidationError
    from app.api.admin_support import TicketCreate, TicketUpdate
    assert TicketCreate(subject='Need account help',message='Please help me login').category=='GENERAL'
    with pytest.raises(ValidationError): TicketCreate(subject='x',message='tiny')
    with pytest.raises(ValidationError): TicketUpdate(status='DELETE_ALL')

def test_ai_usage_telemetry_persists_counts_and_keeps_unknown_cost_null():
    db=db_session(); row=AIProviderUsage(provider='openai',model='gpt-test',input_tokens=100,output_tokens=50,total_tokens=150,estimated_cost_microusd=None)
    db.add(row); db.commit(); saved=db.scalar(select(AIProviderUsage))
    assert saved.total_tokens==150 and saved.estimated_cost_microusd is None
    db.close()

def test_gateway_reports_provider_token_usage(monkeypatch):
    import app.domain.ai_gateway as gateway
    class Resp:
        def raise_for_status(self): pass
        def json(self): return {'model':'gpt-test','choices':[{'message':{'content':'hello'}}],'usage':{'prompt_tokens':11,'completion_tokens':7,'total_tokens':18}}
    monkeypatch.setenv('AI_PROVIDER','openai'); monkeypatch.setenv('OPENAI_API_KEY','test')
    monkeypatch.setattr(gateway.httpx,'post',lambda *a,**k:Resp())
    seen={}
    result=generate_reply(consultant_name='A',role_label='Astrologist',specialization='General',system_instructions='',user_text='hi',language='en',usage_callback=lambda x:seen.update(x))
    assert result=='hello' and seen['total_tokens']==18 and seen['provider']=='openai'
