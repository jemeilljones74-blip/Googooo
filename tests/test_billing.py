import hashlib
import hmac
import json

import pytest

from lumencad.billing import (
    BillingConfigurationError,
    BillingSignatureError,
    configured_price_plan,
    verify_stripe_webhook,
)


def signed(payload, secret="whsec_test", timestamp=1000):
    digest = hmac.new(secret.encode(), str(timestamp).encode() + b"." + payload, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"


def event_bytes():
    return json.dumps({
        "id": "evt_test_123",
        "type": "customer.subscription.updated",
        "created": 1000,
        "data": {"object": {
            "id": "sub_test",
            "customer": "cus_test",
            "items": {"data": [{"price": {"id": "price_project"}}]},
        }},
    }).encode()


def test_valid_signature_returns_verified_event():
    payload = event_bytes()
    event = verify_stripe_webhook(payload, signed(payload), secret="whsec_test", now=1000)
    assert event.event_id == "evt_test_123"
    assert event.event_type == "customer.subscription.updated"
    assert event.customer_id == "cus_test"
    assert event.price_ids == ("price_project",)


def test_invalid_signature_is_rejected():
    with pytest.raises(BillingSignatureError, match="verification failed"):
        verify_stripe_webhook(event_bytes(), "t=1000,v1=bad", secret="whsec_test", now=1000)


def test_stale_signature_is_rejected():
    payload = event_bytes()
    with pytest.raises(BillingSignatureError, match="outside"):
        verify_stripe_webhook(payload, signed(payload), secret="whsec_test", now=2000)


def test_missing_secret_fails_closed(monkeypatch):
    monkeypatch.delenv("STRIPE_WEBHOOK_SECRET", raising=False)
    with pytest.raises(BillingConfigurationError):
        verify_stripe_webhook(event_bytes(), "t=1000,v1=x", now=1000)


def test_unsupported_event_is_rejected_after_signature_verification():
    payload = json.dumps({"id": "evt_x", "type": "charge.succeeded", "created": 1000, "data": {"object": {}}}).encode()
    with pytest.raises(BillingSignatureError, match="not supported"):
        verify_stripe_webhook(payload, signed(payload), secret="whsec_test", now=1000)


def test_price_plan_comes_only_from_server_configuration(monkeypatch):
    monkeypatch.setenv("STRIPE_PROJECT_PRICE_ID", "price_project")
    monkeypatch.setenv("STRIPE_STUDIO_PRICE_ID", "price_studio")
    assert configured_price_plan("price_project") == "project"
    assert configured_price_plan("price_studio") == "studio"
    assert configured_price_plan("price_unconfigured") is None
    assert configured_price_plan("project") is None
