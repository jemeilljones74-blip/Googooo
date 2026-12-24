"""Fail-closed Stripe webhook signature verification primitives.

This module verifies webhook authenticity only. It does not persist subscription
state or grant entitlements; callers must store verified events idempotently
and resolve plans from server-configured Stripe Price IDs.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from dataclasses import dataclass
from typing import Any


class BillingConfigurationError(RuntimeError):
    pass


class BillingSignatureError(PermissionError):
    pass


@dataclass(frozen=True)
class VerifiedBillingEvent:
    event_id: str
    event_type: str
    created: int
    object_id: str | None
    customer_id: str | None
    price_ids: tuple[str, ...]


_ALLOWED_EVENT_TYPES = frozenset({
    "checkout.session.completed",
    "customer.subscription.created",
    "customer.subscription.updated",
    "customer.subscription.deleted",
    "invoice.paid",
    "invoice.payment_failed",
})


def verify_stripe_webhook(
    payload: bytes,
    signature_header: str,
    *,
    secret: str | None = None,
    now: int | None = None,
    tolerance_seconds: int = 300,
) -> VerifiedBillingEvent:
    """Verify Stripe's timestamped HMAC-SHA256 signature before parsing claims."""
    signing_secret = (secret if secret is not None else os.environ.get("STRIPE_WEBHOOK_SECRET", "")).strip()
    if not signing_secret:
        raise BillingConfigurationError("STRIPE_WEBHOOK_SECRET is not configured.")
    if not isinstance(payload, bytes) or not payload or len(payload) > 1_000_000:
        raise BillingSignatureError("Webhook payload is empty or exceeds the 1 MB limit.")
    if not isinstance(tolerance_seconds, int) or not 1 <= tolerance_seconds <= 900:
        raise ValueError("Signature tolerance must be between 1 and 900 seconds.")

    fields: dict[str, list[str]] = {}
    for part in str(signature_header or "").split(","):
        key, sep, value = part.strip().partition("=")
        if sep and key and value:
            fields.setdefault(key, []).append(value)
    timestamps = fields.get("t", [])
    signatures = fields.get("v1", [])
    if len(timestamps) != 1 or not signatures:
        raise BillingSignatureError("Stripe signature header is malformed.")
    try:
        timestamp = int(timestamps[0])
    except ValueError as exc:
        raise BillingSignatureError("Stripe signature timestamp is invalid.") from exc
    current = int(time.time()) if now is None else int(now)
    if abs(current - timestamp) > tolerance_seconds:
        raise BillingSignatureError("Stripe webhook timestamp is outside the allowed tolerance.")

    signed = str(timestamp).encode("ascii") + b"." + payload
    expected = hmac.new(signing_secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, candidate) for candidate in signatures):
        raise BillingSignatureError("Stripe webhook signature verification failed.")

    try:
        event: Any = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BillingSignatureError("Verified payload is not valid UTF-8 JSON.") from exc
    if not isinstance(event, dict):
        raise BillingSignatureError("Stripe event must be a JSON object.")
    event_id = event.get("id")
    event_type = event.get("type")
    created = event.get("created")
    data = event.get("data")
    obj = data.get("object") if isinstance(data, dict) else None
    if not isinstance(event_id, str) or not event_id.startswith("evt_"):
        raise BillingSignatureError("Stripe event has no valid event ID.")
    if event_type not in _ALLOWED_EVENT_TYPES or not isinstance(created, int) or not isinstance(obj, dict):
        raise BillingSignatureError("Stripe event type or structure is not supported.")

    price_ids: set[str] = set()
    lines = obj.get("lines", {}).get("data", []) if isinstance(obj.get("lines"), dict) else []
    items = obj.get("items", {}).get("data", []) if isinstance(obj.get("items"), dict) else []
    for item in list(lines) + list(items):
        price = item.get("price") if isinstance(item, dict) else None
        price_id = price.get("id") if isinstance(price, dict) else None
        if isinstance(price_id, str) and price_id.startswith("price_"):
            price_ids.add(price_id)
    direct_price = obj.get("price")
    if isinstance(direct_price, dict) and isinstance(direct_price.get("id"), str):
        if direct_price["id"].startswith("price_"):
            price_ids.add(direct_price["id"])

    return VerifiedBillingEvent(
        event_id=event_id,
        event_type=event_type,
        created=created,
        object_id=obj.get("id") if isinstance(obj.get("id"), str) else None,
        customer_id=obj.get("customer") if isinstance(obj.get("customer"), str) else None,
        price_ids=tuple(sorted(price_ids)),
    )


def configured_price_plan(price_id: str) -> str | None:
    """Resolve a Stripe Price ID only through server-side environment mapping."""
    candidate = str(price_id or "").strip()
    if not candidate.startswith("price_"):
        return None
    mapping = {
        os.environ.get("STRIPE_PROJECT_PRICE_ID", "").strip(): "project",
        os.environ.get("STRIPE_STUDIO_PRICE_ID", "").strip(): "studio",
    }
    return mapping.get(candidate) if candidate in mapping and candidate else None
