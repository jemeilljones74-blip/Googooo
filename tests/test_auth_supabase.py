from types import SimpleNamespace

import pytest

from lumencad.auth_supabase import (
    AuthenticationConfigurationError,
    AuthenticationError,
    verify_access_token,
)


def setup_env(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "public-anon-key")


def test_valid_token_returns_provider_verified_identity(monkeypatch):
    setup_env(monkeypatch)
    class Auth:
        def get_user(self, token):
            assert token == "valid-token"
            return SimpleNamespace(user=SimpleNamespace(
                id="provider-user-123",
                email="user@example.test",
                email_confirmed_at="2026-01-01T00:00:00Z",
                app_metadata={"role": "authenticated"},
            ))
    client = SimpleNamespace(auth=Auth())
    identity = verify_access_token("valid-token", client_factory=lambda url, key: client)
    assert identity.subject == "provider-user-123"
    assert identity.issuer == "https://example.supabase.co/auth/v1"
    assert identity.email == "user@example.test"
    assert identity.email_verified is True


def test_missing_configuration_fails_closed(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    with pytest.raises(AuthenticationConfigurationError):
        verify_access_token("valid-token")


@pytest.mark.parametrize("token", ["", "contains spaces", "x" * 16385])
def test_malformed_token_rejected(monkeypatch, token):
    setup_env(monkeypatch)
    with pytest.raises(AuthenticationError):
        verify_access_token(token, client_factory=lambda *_: None)


def test_provider_failure_fails_closed(monkeypatch):
    setup_env(monkeypatch)
    class Auth:
        def get_user(self, token):
            raise RuntimeError("provider unavailable")
    with pytest.raises(AuthenticationError):
        verify_access_token("valid-token", client_factory=lambda *_: SimpleNamespace(auth=Auth()))


def test_missing_provider_user_rejected(monkeypatch):
    setup_env(monkeypatch)
    class Auth:
        def get_user(self, token):
            return SimpleNamespace(user=None)
    with pytest.raises(AuthenticationError):
        verify_access_token("valid-token", client_factory=lambda *_: SimpleNamespace(auth=Auth()))
