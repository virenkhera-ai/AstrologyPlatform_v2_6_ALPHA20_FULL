"""DB-backed marketing delivery worker. Run: python -m app.domain.marketing_worker"""
from __future__ import annotations
import json, os, time
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, or_
from app.db.session import SessionLocal
from app.db.models import MarketingDelivery, MarketingEvent, MarketingPlatformConfig, MarketingCredentialVault, WorkerHeartbeat
from app.domain.marketing_delivery import dispatch_event
from app.domain.credential_vault import decrypt_credentials, VaultNotConfigured


def process_batch(limit: int = 25) -> dict:
    db = SessionLocal()
    results = []
    try:
        now = datetime.now(timezone.utc)
        rows = list(db.scalars(select(MarketingDelivery).where(
            MarketingDelivery.status.in_(["PENDING", "RETRY"]),
            MarketingDelivery.attempts < 8,
            or_(MarketingDelivery.next_attempt_at.is_(None), MarketingDelivery.next_attempt_at <= now)
        ).order_by(MarketingDelivery.id).limit(limit)))
        for delivery in rows:
            config = db.scalar(select(MarketingPlatformConfig).where(MarketingPlatformConfig.platform == delivery.platform))
            event = db.scalar(select(MarketingEvent).where(MarketingEvent.event_id == delivery.event_id))
            if not config or not config.is_enabled or not event or not event.consent_marketing:
                delivery.status, delivery.last_error_code = "SKIPPED", "DISABLED_OR_NO_CONSENT"
                continue
            if config.test_mode:
                delivery.status, delivery.last_error_code = "BLOCKED", "TEST_MODE_DELIVERY_NOT_CONFIGURED"
                continue
            if not json.loads(config.event_mapping_json or "{}").get(event.event_name, False):
                delivery.status, delivery.last_error_code = "SKIPPED", "EVENT_MAPPING_DISABLED"
                continue
            vault = db.scalar(select(MarketingCredentialVault).where(MarketingCredentialVault.platform == delivery.platform))
            try:
                credentials = decrypt_credentials(vault.encrypted_payload) if vault else {}
            except VaultNotConfigured:
                delivery.status, delivery.last_error_code = "BLOCKED", "CREDENTIAL_VAULT_DECRYPTION_FAILED"
                continue
            status, code, error = dispatch_event(delivery.platform, {
                "event_id": event.event_id, "event_name": event.event_name,
                "anonymous_id": event.anonymous_id, "occurred_at": event.occurred_at,
                "value_paise": event.value_paise or 0, "currency": event.currency or "INR"
            }, credentials=credentials)
            delivery.attempts += 1
            delivery.provider_response_code, delivery.last_error_code = code, error
            delivery.status = status
            if status in {"RETRY", "FAILED"}:
                if delivery.attempts >= 8:
                    delivery.status = "DEAD_LETTER"
                else:
                    delivery.status = "RETRY"
                    delivery.next_attempt_at = now + timedelta(seconds=min(3600, 30 * (2 ** (delivery.attempts - 1))))
            elif status == "SENT":
                delivery.next_attempt_at = None
            results.append({"delivery_id": delivery.id, "status": delivery.status})
        heartbeat = db.scalar(select(WorkerHeartbeat).where(WorkerHeartbeat.worker_name == "marketing"))
        if heartbeat is None:
            heartbeat = WorkerHeartbeat(worker_name="marketing")
            db.add(heartbeat)
        heartbeat.last_seen_at = now
        heartbeat.last_batch_at = now
        heartbeat.last_processed = len(rows)
        heartbeat.last_error_code = None
        db.commit()
        return {"processed": len(rows), "results": results}
    finally:
        db.close()

if __name__ == "__main__":
    interval = max(5, int(os.getenv("MARKETING_WORKER_INTERVAL_SECONDS", "30")))
    while True:
        try:
            print(json.dumps(process_batch(), default=str), flush=True)
        except Exception as exc:
            print(json.dumps({"worker_error": type(exc).__name__}), flush=True)
        time.sleep(interval)
