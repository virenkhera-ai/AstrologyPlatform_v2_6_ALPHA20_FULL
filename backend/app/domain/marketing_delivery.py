from __future__ import annotations
import os, time
from datetime import timezone
import httpx

class DeliveryConfigError(Exception):
    pass


def _event_time(value):
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return int(value.timestamp())


def dispatch_event(platform: str, event: dict, *, client=None, credentials: dict | None = None) -> tuple[str, int | None, str | None]:
    """Send a minimal, consented conversion event. Never sends birth/chat/profile data."""
    platform = platform.upper()
    credentials = credentials or {}
    event_id = event["event_id"]
    name = event["event_name"]
    event_time = _event_time(event["occurred_at"])
    own_client = client is None
    client = client or httpx.Client(timeout=12.0)
    try:
        if platform == "META":
            pixel, token = credentials.get("pixel_id") or os.getenv("META_PIXEL_ID"), credentials.get("access_token") or os.getenv("META_CAPI_ACCESS_TOKEN")
            if not pixel or not token:
                raise DeliveryConfigError("META_CREDENTIALS_MISSING")
            body = {"data": [{"event_name": name.title().replace("_", ""), "event_time": event_time,
                    "event_id": event_id, "action_source": "app", "user_data": {"external_id": []},
                    "custom_data": {"currency": event.get("currency", "INR"),
                                    "value": event.get("value_paise", 0) / 100}}]}
            if os.getenv("META_TEST_EVENT_CODE"):
                body["test_event_code"] = os.getenv("META_TEST_EVENT_CODE")
            response = client.post(f"https://graph.facebook.com/v22.0/{pixel}/events",
                                   params={"access_token": token}, json=body)
        elif platform == "GOOGLE":
            measurement_id, api_secret = credentials.get("measurement_id") or os.getenv("GA4_MEASUREMENT_ID"), credentials.get("api_secret") or os.getenv("GA4_API_SECRET")
            if not measurement_id or not api_secret:
                raise DeliveryConfigError("GOOGLE_CREDENTIALS_MISSING")
            body = {"client_id": event["anonymous_id"], "timestamp_micros": str(event_time * 1_000_000),
                    "events": [{"name": name.lower(), "params": {"transaction_id": event_id,
                    "currency": event.get("currency", "INR"), "value": event.get("value_paise", 0) / 100}}]}
            response = client.post("https://www.google-analytics.com/mp/collect",
                params={"measurement_id": measurement_id, "api_secret": api_secret}, json=body)
        elif platform == "TIKTOK":
            pixel, token = credentials.get("pixel_code") or os.getenv("TIKTOK_PIXEL_CODE"), credentials.get("access_token") or os.getenv("TIKTOK_ACCESS_TOKEN")
            if not pixel or not token:
                raise DeliveryConfigError("TIKTOK_CREDENTIALS_MISSING")
            body = {"pixel_code": pixel, "event": name.title().replace("_", ""),
                    "event_id": event_id, "timestamp": str(event_time), "context": {"user": {}},
                    "properties": {"currency": event.get("currency", "INR"),
                                   "value": event.get("value_paise", 0) / 100}}
            response = client.post("https://business-api.tiktok.com/open_api/v1.3/event/track/",
                headers={"Access-Token": token}, json={"data": [body]})
        elif platform == "CHATGPT":
            # No public conversion dispatch adapter is assumed. Retain UTM attribution only.
            return "ATTRIBUTION_ONLY", None, "NO_PUBLIC_CONVERSION_API_CONFIGURED"
        else:
            return "SKIPPED", None, "UNSUPPORTED_PLATFORM"
        if 200 <= response.status_code < 300:
            return "SENT", response.status_code, None
        return "FAILED", response.status_code, f"HTTP_{response.status_code}"
    except DeliveryConfigError as exc:
        return "BLOCKED", None, str(exc)
    except httpx.HTTPError as exc:
        return "RETRY", None, type(exc).__name__.upper()
    finally:
        if own_client:
            client.close()
