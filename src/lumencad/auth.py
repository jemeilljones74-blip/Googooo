"""OIDC login gate for the LUMEN CAD Streamlit application.

Streamlit validates the OIDC response using the configured identity provider.
This module extracts only the stable issuer/subject pair as the application
identity. It does not implement password storage or replace resource-level
authorization, which must be enforced by future persistence/API layers.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping
import time


@dataclass(frozen=True)
class AuthenticatedPrincipal:
    """Stable identity derived from verified OIDC claims."""

    issuer: str
    subject: str
    email: str | None = None
    expires_at: int = 0


def principal_from_verified_claims(
    claims: Mapping[str, Any],
) -> AuthenticatedPrincipal:
    """Build a principal from claims already validated by Streamlit OIDC."""
    issuer = claims.get("iss")
    subject = claims.get("sub")
    if not isinstance(issuer, str) or not issuer.strip():
        raise ValueError("Verified OIDC issuer claim is required")
    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("Verified OIDC subject claim is required")
    expires_at = claims.get("exp")
    if isinstance(expires_at, bool) or not isinstance(expires_at, (int, float)):
        raise ValueError("Verified OIDC expiration claim is required")
    if expires_at <= time.time():
        raise ValueError("OIDC identity token has expired")
    not_before = claims.get("nbf")
    if not_before is not None:
        if isinstance(not_before, bool) or not isinstance(not_before, (int, float)):
            raise ValueError("OIDC not-before claim must be numeric")
        if not_before > time.time():
            raise ValueError("OIDC identity token is not active yet")
    email = claims.get("email")
    if not isinstance(email, str) or not email.strip():
        email = None
    return AuthenticatedPrincipal(
        issuer=issuer.strip(),
        subject=subject.strip(),
        email=email,
        expires_at=int(expires_at),
    )


def require_authenticated_user() -> AuthenticatedPrincipal:
    """Require a Streamlit-authenticated OIDC session or stop the app."""
    import streamlit as st

    if not getattr(st.user, "is_logged_in", False):
        logo_path = Path(__file__).resolve().parents[2] / "assets" / "lumen-cad-logo.webp"
        if logo_path.is_file():
            st.image(str(logo_path), width=360)
        st.title("LUMEN CAD")
        st.caption("FROM PAPER TO PRECISION IN 3D")
        # Streamlit's OIDC provider is configured in .streamlit/secrets.toml.
        # Check before rendering a sign-in action so a missing provider never
        # becomes an uncaught StreamlitAuthError/traceback for end users.
        try:
            auth_config = st.secrets.get("auth", {})
            has_provider = bool(
                auth_config.get("client_id")
                and auth_config.get("client_secret")
                and auth_config.get("server_metadata_url")
                and auth_config.get("redirect_uri")
                and auth_config.get("cookie_secret")
            )
        except Exception:
            has_provider = False

        if not has_provider:
            st.error("Sign-in is not configured for this deployment.")
            st.info(
                "The deployment administrator must register an OpenID Connect "
                "application with an identity provider and configure the "
                "[auth] settings in .streamlit/secrets.toml before sign-in "
                "can be enabled. No workspace data is exposed until "
                "authentication is configured."
            )
            st.stop()

        st.info("Sign in with the configured identity provider to access the workspace.")
        if st.button("Sign in", type="primary"):
            try:
                st.login()
            except Exception as exc:
                st.error("The identity provider could not start sign-in. Check the deployment's OIDC configuration.")
                st.caption(f"Authentication setup error: {type(exc).__name__}")
        st.stop()

    try:
        principal = principal_from_verified_claims(
            {
                "iss": getattr(st.user, "iss", None),
                "sub": getattr(st.user, "sub", None),
                "email": getattr(st.user, "email", None),
                "exp": getattr(st.user, "exp", None),
                "nbf": getattr(st.user, "nbf", None),
            }
        )
    except ValueError as exc:
        st.error(f"Your sign-in session cannot be accepted: {exc}")
        st.logout()
        st.stop()
    with st.sidebar:
        st.caption(f"Signed in: {principal.email or principal.subject}")
        if st.button("Sign out"):
            st.logout()
    return principal
