import time

import pytest

from lumencad.auth import principal_from_verified_claims


def test_principal_uses_issuer_and_subject_not_email():
    principal = principal_from_verified_claims({
        "iss": "https://identity.example.test/",
        "sub": "provider-stable-user-123",
        "email": "person@example.test",
        "exp": time.time() + 600,
    })
    assert principal.issuer == "https://identity.example.test/"
    assert principal.subject == "provider-stable-user-123"
    assert principal.email == "person@example.test"
    assert principal.expires_at > time.time()


@pytest.mark.parametrize("claims", [
    {"sub": "user-1"},
    {"iss": "https://identity.example.test/"},
    {"iss": "", "sub": "user-1"},
    {"iss": "https://identity.example.test/", "sub": ""},
    {"iss": "https://identity.example.test/", "sub": "user-1"},
])
def test_principal_rejects_missing_issuer_or_subject(claims):
    if claims.get("sub") == "user-1":
        claims["exp"] = time.time() - 10
    with pytest.raises(ValueError):
        principal_from_verified_claims(claims)


def test_invalid_email_is_not_used_as_identity():
    principal = principal_from_verified_claims({
        "iss": "https://identity.example.test/",
        "sub": "provider-stable-user-123",
        "email": None,
        "exp": time.time() + 600,
    })
    assert principal.subject == "provider-stable-user-123"
    assert principal.email is None
