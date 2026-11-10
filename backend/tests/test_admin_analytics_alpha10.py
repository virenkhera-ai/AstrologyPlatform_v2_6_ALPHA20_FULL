from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.db.base import Base
from app.api.admin_analytics import business_analytics, marketing_analytics, system_health

def make_db():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return Session(engine)

def test_business_analytics_empty_database_is_explicit_and_safe():
    db = make_db()
    result = business_analytics(days=30, db=db)
    assert result['verified_gross_revenue_paise'] == 0
    assert result['verified_paid_orders'] == 0
    assert result['ai_usage_by_type'] == []
    assert 'not available' in result['ai_cost_note']
    db.close()

def test_marketing_analytics_does_not_claim_roas_without_spend():
    db = make_db()
    result = marketing_analytics(days=30, db=db)
    assert result['event_counts'] == {}
    assert result['campaigns'] == []
    assert 'not calculated' in result['roas_note']
    db.close()

def test_system_health_discloses_unverified_dependencies():
    db = make_db()
    result = system_health(db=db)
    assert result['checks']['database_query'] == 'ok'
    assert result['checks']['provider_connectivity'] == 'not_checked'
    assert result['checks']['background_worker'] == 'not_verified'
    db.close()
