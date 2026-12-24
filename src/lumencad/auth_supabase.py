"""Supabase Auth token-verification adapter.

This server-side adapter verifies a bearer token by asking the configured
Supabase Auth service for the authenticated user. It deliberately does not
trust user IDs, roles, or plan claims supplied separately by the browser.

The Streamlit application uses this adapter to verify access tokens before
constructing a tenant-scoped project repository. Production deployment still
requires a configured Supabase project, applied RLS migration, and live
cross-account acceptance tests.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable


class AuthenticationConfigurationError(RuntimeError):
    pass


class AuthenticationError(PermissionError):
    pass


@dataclass(frozen=True)
class VerifiedIdentity:
    issuer: str
    subject: str
    email: str | None
    email_verified: bool


def _settings() -> tuple[str, str]:
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_ANON_KEY", "").strip()
    if not url or not key:
        raise AuthenticationConfigurationError(
            "SUPABASE_URL and SUPABASE_ANON_KEY must be configured in the server secret manager."
        )
    if not url.startswith("https://"):
        raise AuthenticationConfigurationError("Supabase Auth must use an HTTPS project URL.")
    return url, key


def verify_access_token(
    access_token: str,
    *,
    client_factory: Callable[[str, str], Any] | None = None,
) -> VerifiedIdentity:
    """Verify token remotely and return only the provider's authenticated identity."""
    token = str(access_token or "").strip()
    if not token or len(token) > 16384 or any(ch.isspace() for ch in token):
        raise AuthenticationError("A valid bearer access token is required.")
    url, key = _settings()
    try:
        if client_factory is None:
            from supabase import create_client
            client_factory = create_client
        client = client_factory(url, key)
        response = client.auth.get_user(token)
        user = getattr(response, "user", None)
        if user is None:
            raise AuthenticationError("The identity provider did not return an authenticated user.")
        subject = str(getattr(user, "id", "") or "").strip()
        if not subject:
            raise AuthenticationError("The identity provider returned no stable subject identifier.")
        email_value = getattr(user, "email", None)
        email = str(email_value).strip().lower() if email_value else None
        app_metadata = getattr(user, "app_metadata", {}) or {}
        # The issuer is the configured Supabase Auth project, never a client claim.
        return VerifiedIdentity(
            issuer=f"{url}/auth/v1",
            subject=subject,
            email=email,
            email_verified=bool(getattr(user, "email_confirmed_at", None)),
        )
    except AuthenticationError:
        raise
    except Exception as exc:
        raise AuthenticationError("Access token could not be verified.") from exc
