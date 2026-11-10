"""Pure domain rules for plan validity, credit expiry and access control."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum


class AccessDenied(Exception):
    pass


class LedgerKind(str, Enum):
    PURCHASE = "PURCHASE"
    BONUS = "BONUS"
    CONSULTATION_DEBIT = "CONSULTATION_DEBIT"
    EXPIRED = "EXPIRED"
    REFUND = "REFUND"
    ADMIN_ADJUSTMENT = "ADMIN_ADJUSTMENT"
    PLAN_REPLACED = "PLAN_REPLACED"


@dataclass
class Plan:
    plan_id: str
    price_paise: int
    paid_credits: int
    bonus_credits: int
    started_at: datetime
    expires_at: datetime
    active: bool = True

    @property
    def total_credits(self) -> int:
        return self.paid_credits + self.bonus_credits


@dataclass
class Wallet:
    paid_credits: int = 0
    bonus_credits: int = 0

    @property
    def balance(self) -> int:
        return self.paid_credits + self.bonus_credits


@dataclass(frozen=True)
class LedgerEntry:
    kind: LedgerKind
    credits_delta: int
    created_at: datetime
    plan_id: str
    description: str


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def plan_is_valid(plan: Plan | None, now: datetime | None = None) -> bool:
    now = now or utc_now()
    return bool(plan and plan.active and plan.started_at <= now < plan.expires_at)


def can_browse_consultants(is_logged_in: bool) -> bool:
    return is_logged_in


def can_view_chat_history(plan: Plan | None, wallet: Wallet | None = None, now: datetime | None = None) -> bool:
    """History is gated by subscription validity only, never by credit balance."""
    return plan_is_valid(plan, now)


def can_start_chat(plan: Plan | None, wallet: Wallet, now: datetime | None = None) -> bool:
    """New messages require both an unexpired plan and positive credits."""
    return plan_is_valid(plan, now) and wallet.balance > 0


def require_history_access(plan: Plan | None, wallet: Wallet | None = None, now: datetime | None = None) -> None:
    if not can_view_chat_history(plan, wallet, now):
        raise AccessDenied("An active, unexpired plan is required to view chat history.")


def replace_plan(
    current: Plan | None,
    wallet: Wallet,
    new_plan_id: str,
    price_paise: int,
    paid_credits: int,
    bonus_credits: int,
    payment_verified: bool,
    now: datetime | None = None,
) -> tuple[Plan, list[LedgerEntry]]:
    """Immediately replace current plan, but only after verified payment.

    The caller must persist plan, wallet and ledger atomically in one DB transaction.
    """
    if not payment_verified:
        raise ValueError("Payment must be verified before plan activation.")
    now = now or utc_now()
    entries: list[LedgerEntry] = []
    if current and current.active:
        current.active = False
        forfeited = wallet.balance
        if forfeited:
            entries.append(LedgerEntry(LedgerKind.EXPIRED, -forfeited, now, current.plan_id,
                                      "Unused credits expired due to immediate plan replacement"))
        entries.append(LedgerEntry(LedgerKind.PLAN_REPLACED, 0, now, current.plan_id,
                                   f"Replaced by plan {new_plan_id}"))
    wallet.paid_credits = paid_credits
    wallet.bonus_credits = bonus_credits
    new_plan = Plan(
        plan_id=new_plan_id,
        price_paise=price_paise,
        paid_credits=paid_credits,
        bonus_credits=bonus_credits,
        started_at=now,
        expires_at=now + timedelta(days=30),
        active=True,
    )
    entries.append(LedgerEntry(LedgerKind.PURCHASE, paid_credits, now, new_plan_id, "Verified plan purchase"))
    if bonus_credits:
        entries.append(LedgerEntry(LedgerKind.BONUS, bonus_credits, now, new_plan_id, "Plan bonus credits"))
    return new_plan, entries


def expire_plan(plan: Plan, wallet: Wallet, now: datetime | None = None) -> LedgerEntry | None:
    now = now or utc_now()
    if now < plan.expires_at or not plan.active:
        return None
    plan.active = False
    expired = wallet.balance
    wallet.paid_credits = 0
    wallet.bonus_credits = 0
    if not expired:
        return None
    return LedgerEntry(LedgerKind.EXPIRED, -expired, now, plan.plan_id, "Unused credits expired at plan expiry")


def debit_one_credit(wallet: Wallet, plan: Plan, now: datetime | None = None) -> LedgerEntry:
    now = now or utc_now()
    if not plan_is_valid(plan, now) or wallet.balance <= 0:
        raise AccessDenied("A valid plan and available credit are required.")
    # Consume bonus credits first; policy can be configured later if required.
    if wallet.bonus_credits > 0:
        wallet.bonus_credits -= 1
    else:
        wallet.paid_credits -= 1
    return LedgerEntry(LedgerKind.CONSULTATION_DEBIT, -1, now, plan.plan_id, "User message consultation debit")
