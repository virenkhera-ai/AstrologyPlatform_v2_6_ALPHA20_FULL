from __future__ import annotations
import json
from datetime import datetime, timezone, timedelta
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.api.admin_auth import require_permission
from app.db.models import MarketingEvent, AttributionTouch, MarketingPlatformConfig, MarketingDelivery, MarketingCredentialVault, AdminAuditLog, User
from app.db.session import get_db
from app.domain.marketing_delivery import dispatch_event
from app.domain.credential_vault import encrypt_credentials, decrypt_credentials, VaultNotConfigured

router = APIRouter(prefix="/api/v1", tags=["marketing-attribution"])

ALLOWED_EVENTS = {
    "APP_INSTALL", "FIRST_OPEN", "COMPLETE_REGISTRATION", "LOGIN",
    "VIEW_CONSULTANT", "START_CONSULTATION", "FIRST_MESSAGE", "VIEW_PLANS", "INITIATE_CHECKOUT",
}
SERVER_ONLY_EVENTS = {"PURCHASE", "SUBSCRIBE", "RENEWAL", "REFUND"}
PLATFORMS = {"ANDROID", "WEB", "META", "GOOGLE", "TIKTOK", "CHATGPT"}

class MarketingEventInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: str = Field(min_length=8, max_length=100, pattern=r"^[A-Za-z0-9._:-]+$")
    event_name: str = Field(min_length=3, max_length=48)
    anonymous_id: str = Field(min_length=8, max_length=100, pattern=r"^[A-Za-z0-9._:-]+$")
    user_id: int | None = Field(default=None, gt=0)
    platform: Literal["ANDROID", "WEB"] = "ANDROID"
    occurred_at: datetime
    source: str | None = Field(default=None, max_length=80)
    medium: str | None = Field(default=None, max_length=80)
    campaign: str | None = Field(default=None, max_length=160)
    campaign_id: str | None = Field(default=None, max_length=120)
    adset_id: str | None = Field(default=None, max_length=120)
    ad_id: str | None = Field(default=None, max_length=120)
    click_id: str | None = Field(default=None, max_length=240)
    consent_marketing: bool = False
    safe_metadata: dict = Field(default_factory=dict)

class PlatformConfigInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_enabled: bool = False
    test_mode: bool = True
    event_mapping: dict[str, bool] = Field(default_factory=dict)

class PlatformCredentialsInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pixel_id: str | None = Field(default=None, min_length=1, max_length=160)
    access_token: str | None = Field(default=None, min_length=1, max_length=4000)
    measurement_id: str | None = Field(default=None, min_length=1, max_length=160)
    api_secret: str | None = Field(default=None, min_length=1, max_length=500)
    pixel_code: str | None = Field(default=None, min_length=1, max_length=160)


def _aware(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)

@router.post("/marketing/events", status_code=202)
def ingest_marketing_event(payload: MarketingEventInput, db: Session = Depends(get_db)):
    event_name = payload.event_name.upper()
    if event_name in SERVER_ONLY_EVENTS:
        raise HTTPException(403, "Revenue events are accepted only from verified server payment workflows")
    if event_name not in ALLOWED_EVENTS:
        raise HTTPException(422, "Unsupported marketing event")
    # Do not accept free-form profile/chat data. Metadata is limited to harmless diagnostics.
    safe_keys = {"app_version", "os_version", "locale", "screen_name"}
    if not isinstance(payload.safe_metadata, dict) or set(payload.safe_metadata) - safe_keys:
        raise HTTPException(422, "safe_metadata contains unsupported fields")
    if any(not isinstance(v, (str, int, float, bool)) for v in payload.safe_metadata.values()):
        raise HTTPException(422, "safe_metadata values must be scalar")
    if not payload.consent_marketing:
        return {"status": "skipped_no_marketing_consent", "event_id": payload.event_id}
    if payload.user_id is not None and not db.get(User, payload.user_id):
        raise HTTPException(404, "Customer account not found")
    existing = db.scalar(select(MarketingEvent).where(MarketingEvent.event_id == payload.event_id))
    if existing:
        return {"status": "duplicate_ignored", "event_id": payload.event_id}
    occurred = _aware(payload.occurred_at)
    event = MarketingEvent(
        event_id=payload.event_id, event_name=event_name, anonymous_id=payload.anonymous_id,
        user_id=payload.user_id, platform=payload.platform, occurred_at=occurred,
        source=payload.source, medium=payload.medium, campaign=payload.campaign,
        campaign_id=payload.campaign_id, adset_id=payload.adset_id, ad_id=payload.ad_id,
        click_id=payload.click_id, consent_marketing=payload.consent_marketing,
        safe_metadata_json=json.dumps(payload.safe_metadata, separators=(",", ":")),
    )
    db.add(event)
    # Persist an attribution touch only when a campaign/source/click identifier exists.
    if any((payload.source, payload.medium, payload.campaign, payload.campaign_id, payload.ad_id, payload.click_id)):
        db.add(AttributionTouch(
            anonymous_id=payload.anonymous_id, event_id=payload.event_id, event_name=event_name,
            source=payload.source, medium=payload.medium, campaign=payload.campaign,
            campaign_id=payload.campaign_id, adset_id=payload.adset_id, ad_id=payload.ad_id,
            click_id=payload.click_id, occurred_at=occurred,
        ))
    db.commit()
    return {"status": "accepted", "event_id": payload.event_id}

@router.get("/admin/marketing/summary", dependencies=[Depends(require_permission("marketing.manage"))])
def marketing_summary(db: Session = Depends(get_db)):
    event_count = db.scalar(select(func.count(MarketingEvent.id))) or 0
    by_event = db.execute(select(MarketingEvent.event_name, func.count(MarketingEvent.id)).group_by(MarketingEvent.event_name)).all()
    by_platform = db.execute(select(MarketingEvent.platform, func.count(MarketingEvent.id)).group_by(MarketingEvent.platform)).all()
    configs = list(db.scalars(select(MarketingPlatformConfig).order_by(MarketingPlatformConfig.platform)))
    return {"total_events": event_count, "events": {k: v for k, v in by_event},
            "platforms": {k: v for k, v in by_platform},
            "configurations": [{"platform": c.platform, "is_enabled": c.is_enabled,
                "test_mode": c.test_mode, "credential_status": c.credential_status,
                "event_mapping": json.loads(c.event_mapping_json or "{}")} for c in configs]}

@router.get("/admin/marketing/attribution/{anonymous_id}", dependencies=[Depends(require_permission("marketing.manage"))])
def attribution_journey(anonymous_id: str, db: Session = Depends(get_db)):
    rows = list(db.scalars(select(AttributionTouch).where(AttributionTouch.anonymous_id == anonymous_id).order_by(AttributionTouch.occurred_at, AttributionTouch.id)))
    if not rows:
        return {"anonymous_id": anonymous_id, "first_touch": None, "last_touch": None, "assisted_touches": []}
    def item(x):
        return {"event_id": x.event_id, "event_name": x.event_name, "source": x.source, "medium": x.medium,
                "campaign": x.campaign, "campaign_id": x.campaign_id, "adset_id": x.adset_id,
                "ad_id": x.ad_id, "click_id": x.click_id, "occurred_at": x.occurred_at}
    return {"anonymous_id": anonymous_id, "first_touch": item(rows[0]),
            "last_touch": item(rows[-1]), "assisted_touches": [item(x) for x in rows[1:-1]]}

@router.put("/admin/marketing/platforms/{platform}", dependencies=[Depends(require_permission("marketing.manage"))])
def update_platform_config(platform: str, payload: PlatformConfigInput, request: Request,
                           admin=Depends(require_permission("marketing.manage")), db: Session = Depends(get_db)):
    platform = platform.upper()
    if platform not in {"META", "GOOGLE", "TIKTOK", "CHATGPT"}:
        raise HTTPException(404, "Unsupported marketing platform")
    if set(payload.event_mapping) - (ALLOWED_EVENTS | SERVER_ONLY_EVENTS):
        raise HTTPException(422, "Unsupported event mapping key")
    actor, role, _ = admin
    config = db.scalar(select(MarketingPlatformConfig).where(MarketingPlatformConfig.platform == platform))
    if not config:
        config = MarketingPlatformConfig(platform=platform)
        db.add(config)
    config.is_enabled = payload.is_enabled
    config.test_mode = payload.test_mode
    config.event_mapping_json = json.dumps(payload.event_mapping, separators=(",", ":"))
    db.add(AdminAuditLog(actor=actor.email, role_code=role.code, action="MARKETING_CONFIG_UPDATED",
        resource_type="MARKETING_PLATFORM", resource_id=platform, outcome="SUCCESS",
        ip_address=request.client.host if request.client else None,
        details_json=json.dumps({"is_enabled": payload.is_enabled, "test_mode": payload.test_mode})))
    db.commit()
    return {"platform": platform, "is_enabled": config.is_enabled, "test_mode": config.test_mode,
            "credential_status": config.credential_status, "event_mapping": json.loads(config.event_mapping_json)}


@router.get("/admin/marketing/deliveries", dependencies=[Depends(require_permission("marketing.manage"))])
def marketing_delivery_status(db: Session = Depends(get_db), limit: int = Query(default=100, ge=1, le=500)):
    rows = list(db.scalars(select(MarketingDelivery).order_by(MarketingDelivery.created_at.desc()).limit(limit)))
    return [{"id": x.id, "event_id": x.event_id, "platform": x.platform, "status": x.status,
             "attempts": x.attempts, "last_error_code": x.last_error_code,
             "provider_response_code": x.provider_response_code, "created_at": x.created_at}
            for x in rows]

@router.post("/admin/marketing/deliveries/process", dependencies=[Depends(require_permission("marketing.manage"))])
def process_marketing_deliveries(db: Session = Depends(get_db), limit: int = Query(default=25, ge=1, le=100)):
    pending = list(db.scalars(select(MarketingDelivery).where(
        MarketingDelivery.status.in_(["PENDING", "RETRY"]), MarketingDelivery.attempts < 8,
        (MarketingDelivery.next_attempt_at.is_(None) | (MarketingDelivery.next_attempt_at <= datetime.now(timezone.utc)))
    ).order_by(MarketingDelivery.id).limit(limit)))
    results = []
    for delivery in pending:
        config = db.scalar(select(MarketingPlatformConfig).where(MarketingPlatformConfig.platform == delivery.platform))
        event = db.scalar(select(MarketingEvent).where(MarketingEvent.event_id == delivery.event_id))
        if not config or not config.is_enabled or not event or not event.consent_marketing:
            delivery.status = "SKIPPED"; delivery.last_error_code = "DISABLED_OR_NO_CONSENT"
            results.append({"id": delivery.id, "status": delivery.status}); continue
        mapping = json.loads(config.event_mapping_json or "{}")
        if not mapping.get(event.event_name, False):
            delivery.status = "SKIPPED"; delivery.last_error_code = "EVENT_MAPPING_DISABLED"
            results.append({"id": delivery.id, "status": delivery.status}); continue
        if config.test_mode:
            delivery.status = "BLOCKED"; delivery.last_error_code = "TEST_MODE_DELIVERY_NOT_CONFIGURED"
            results.append({"id": delivery.id, "status": delivery.status}); continue
        vault_row = db.scalar(select(MarketingCredentialVault).where(MarketingCredentialVault.platform == delivery.platform))
        credentials = {}
        if vault_row:
            try:
                credentials = decrypt_credentials(vault_row.encrypted_payload)
            except VaultNotConfigured:
                delivery.status = "BLOCKED"; delivery.last_error_code = "CREDENTIAL_VAULT_DECRYPTION_FAILED"
                results.append({"id": delivery.id, "status": delivery.status}); continue
        status, code, error = dispatch_event(delivery.platform, {
            "event_id": event.event_id, "event_name": event.event_name, "anonymous_id": event.anonymous_id,
            "occurred_at": event.occurred_at, "value_paise": event.value_paise or 0,
            "currency": event.currency or "INR"}, credentials=credentials)
        delivery.attempts += 1; delivery.status = status
        delivery.provider_response_code = code; delivery.last_error_code = error
        if status in {"RETRY", "FAILED"} and delivery.attempts < 8:
            delay_seconds = min(3600, 30 * (2 ** (delivery.attempts - 1)))
            delivery.status = "RETRY"
            delivery.next_attempt_at = datetime.now(timezone.utc) + timedelta(seconds=delay_seconds)
        elif status == "SENT":
            delivery.next_attempt_at = None
        elif delivery.attempts >= 8 and status in {"RETRY", "FAILED"}:
            delivery.status = "DEAD_LETTER"
        results.append({"id": delivery.id, "status": delivery.status, "provider_response_code": code, "error_code": error})
    db.commit()
    return {"processed": len(results), "results": results}


@router.put("/admin/marketing/platforms/{platform}/credentials", dependencies=[Depends(require_permission("marketing.manage"))])
def save_platform_credentials(platform: str, payload: PlatformCredentialsInput, request: Request,
                              admin=Depends(require_permission("marketing.manage")), db: Session = Depends(get_db)):
    platform = platform.upper()
    allowed = {"META": {"pixel_id", "access_token"}, "GOOGLE": {"measurement_id", "api_secret"},
               "TIKTOK": {"pixel_code", "access_token"}}
    if platform not in allowed:
        raise HTTPException(404, "Credential vault is not available for this platform")
    values = {k: v for k, v in payload.model_dump(exclude_none=True).items() if k in allowed[platform]}
    if not values:
        raise HTTPException(422, "At least one supported credential is required")
    try:
        encrypted = encrypt_credentials(values)
    except VaultNotConfigured as exc:
        raise HTTPException(503, str(exc)) from exc
    row = db.scalar(select(MarketingCredentialVault).where(MarketingCredentialVault.platform == platform))
    if row is None:
        row = MarketingCredentialVault(platform=platform, encrypted_payload=encrypted)
        db.add(row)
    else:
        row.encrypted_payload = encrypted
    config = db.scalar(select(MarketingPlatformConfig).where(MarketingPlatformConfig.platform == platform))
    if config:
        config.credential_status = "CONFIGURED"
    actor, role, _ = admin
    db.add(AdminAuditLog(actor=actor.email, role_code=role.code, action="MARKETING_CREDENTIALS_UPDATED",
        resource_type="MARKETING_PLATFORM", resource_id=platform, outcome="SUCCESS",
        ip_address=request.client.host if request.client else None,
        details_json=json.dumps({"credential_names": sorted(values.keys())})))
    db.commit()
    return {"platform": platform, "credential_status": "CONFIGURED", "stored_fields": sorted(values.keys()),
            "secrets_returned": False}

@router.get("/admin/marketing/credential-status", dependencies=[Depends(require_permission("marketing.manage"))])
def marketing_credential_status(db: Session = Depends(get_db)):
    rows = list(db.scalars(select(MarketingCredentialVault)))
    return [{"platform": x.platform, "configured": True, "updated_at": x.updated_at,
             "encrypted_at_rest": True} for x in rows]
