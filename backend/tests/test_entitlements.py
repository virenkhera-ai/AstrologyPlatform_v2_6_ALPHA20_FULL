from datetime import datetime, timedelta, timezone
import pytest
from app.domain.entitlements import (
    AccessDenied, Plan, Wallet, can_browse_consultants, can_view_chat_history,
    can_start_chat, replace_plan, expire_plan, debit_one_credit,
)

NOW = datetime(2026, 11, 9, 12, 0, tzinfo=timezone.utc)

def make_plan():
    return Plan("old", 49900, 600, 100, NOW-timedelta(days=2), NOW+timedelta(days=28))

def test_expired_user_can_browse_but_not_chat_or_history():
    expired = Plan("old", 49900, 600, 100, NOW-timedelta(days=31), NOW-timedelta(days=1), False)
    wallet = Wallet(0, 0)
    assert can_browse_consultants(True)
    assert not can_view_chat_history(expired, wallet, NOW)
    assert not can_start_chat(expired, wallet, NOW)

def test_valid_plan_and_credits_allow_history_and_chat():
    assert can_view_chat_history(make_plan(), Wallet(600, 100), NOW)
    assert can_start_chat(make_plan(), Wallet(600, 100), NOW)

def test_zero_credits_lock_new_chat_but_preserve_history_until_plan_expiry():
    plan = make_plan()
    wallet = Wallet(0, 0)
    assert can_view_chat_history(plan, wallet, NOW)
    assert not can_start_chat(plan, wallet, NOW)

def test_plan_expiry_locks_history_even_if_credits_remain():
    expired = Plan("old", 49900, 600, 100, NOW-timedelta(days=31), NOW-timedelta(seconds=1), False)
    wallet = Wallet(600, 100)
    assert not can_view_chat_history(expired, wallet, NOW)
    assert not can_start_chat(expired, wallet, NOW)

def test_replace_plan_requires_verified_payment():
    wallet = Wallet(200, 50)
    with pytest.raises(ValueError):
        replace_plan(make_plan(), wallet, "new", 79900, 1000, 200, False, NOW)
    assert wallet.balance == 250

def test_replace_plan_forfeits_old_balance_and_starts_new_30_day_period():
    old = make_plan()
    wallet = Wallet(200, 50)
    new, ledger = replace_plan(old, wallet, "new", 79900, 1000, 200, True, NOW)
    assert not old.active
    assert new.active and new.started_at == NOW
    assert new.expires_at == NOW + timedelta(days=30)
    assert wallet.balance == 1200
    assert any(x.kind.value == "EXPIRED" and x.credits_delta == -250 for x in ledger)

def test_expiry_clears_unused_credits():
    plan = make_plan()
    wallet = Wallet(200, 50)
    entry = expire_plan(plan, wallet, plan.expires_at + timedelta(seconds=1))
    assert not plan.active
    assert wallet.balance == 0
    assert entry.credits_delta == -250

def test_message_debit_consumes_bonus_first():
    plan = make_plan()
    wallet = Wallet(10, 2)
    entry = debit_one_credit(wallet, plan, NOW)
    assert wallet.bonus_credits == 1
    assert wallet.paid_credits == 10
    assert entry.credits_delta == -1
