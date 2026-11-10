from __future__ import annotations
import hashlib, hmac, os
import httpx
from fastapi import HTTPException

def _credentials():
    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    if not key_id or not key_secret:
        raise HTTPException(status_code=503, detail="Razorpay is not configured")
    return key_id, key_secret

def create_razorpay_order(amount_paise: int, receipt: str) -> dict:
    key_id, key_secret = _credentials()
    try:
        response = httpx.post(
            "https://api.razorpay.com/v1/orders",
            auth=(key_id, key_secret),
            json={"amount": amount_paise, "currency": "INR", "receipt": receipt,
                  "payment_capture": 1},
            timeout=15.0,
        )
        response.raise_for_status()
        data = response.json()
        if data.get("amount") != amount_paise or data.get("currency") != "INR":
            raise HTTPException(status_code=502, detail="Payment gateway order mismatch")
        return data
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Unable to create payment order")

def verify_checkout_signature(order_id: str, payment_id: str, signature: str) -> bool:
    _, secret = _credentials()
    expected = hmac.new(secret.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)

def verify_webhook_signature(raw_body: bytes, signature: str) -> bool:
    secret = os.getenv("RAZORPAY_WEBHOOK_SECRET")
    if not secret:
        raise HTTPException(status_code=503, detail="Razorpay webhook secret is not configured")
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def fetch_razorpay_payment(payment_id: str) -> dict:
    key_id, key_secret = _credentials()
    try:
        response = httpx.get(
            f"https://api.razorpay.com/v1/payments/{payment_id}",
            auth=(key_id, key_secret), timeout=15.0,
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Unable to verify payment status with gateway")


def create_razorpay_refund(payment_id: str, amount_paise: int, reason: str) -> dict:
    """Create a refund at Razorpay; caller must persist and reconcile the gateway result."""
    key_id, key_secret = _credentials()
    try:
        response = httpx.post(
            f"https://api.razorpay.com/v1/payments/{payment_id}/refund",
            auth=(key_id, key_secret),
            json={"amount": amount_paise, "notes": {"reason": reason[:240]}},
            timeout=20.0,
        )
        response.raise_for_status()
        data = response.json()
        if not data.get("id") or data.get("payment_id") != payment_id or data.get("amount") != amount_paise:
            raise HTTPException(status_code=502, detail="Refund gateway response mismatch")
        return data
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="Refund request rejected by payment gateway") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="Refund gateway outcome is unknown; reconcile before retrying") from exc
