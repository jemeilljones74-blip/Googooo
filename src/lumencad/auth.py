"""OIDC login gate for the LUMEN CAD Streamlit application.

Streamlit validates the OIDC response using the configured identity provider.
This module extracts only the stable issuer/subject pair as the application
identity. It does not implement password storage or replace resource-level
authorization, which must be enforced by future persistence/API layers.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class AuthenticatedPrincipal:
    """Stable identity derived from verified OIDC claims."""

    issuer: str
    subject: str
    email: str | None = None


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
    email = claims.get("email")
    if not isinstance(email, str) or not email.strip():
        email = None
    return AuthenticatedPrincipal(
        issuer=issuer.strip(),
        subject=subject.strip(),
        email=email,
    )


def require_authenticated_user() -> AuthenticatedPrincipal:
    """Require a Streamlit-authenticated OIDC session or stop the app."""
    import streamlit as st

    if not st.user.is_logged_in:
        st.title("LUMEN CAD")
        st.info("Sign in with the configured identity provider to access the workspace.")
        if st.button("Sign in", type="primary"):
            st.login()
        st.stop()

    principal = principal_from_verified_claims(
        {
            "iss": getattr(st.user, "iss", None),
            "sub": getattr(st.user, "sub", None),
            "email": getattr(st.user, "email", None),
        }
    )
    with st.sidebar:
        st.caption(f"Signed in: {principal.email or principal.subject}")
        if st.button("Sign out"):
            st.logout()
    return principal
