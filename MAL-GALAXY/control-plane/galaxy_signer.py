"""Private MAL GALAXY DNA signing service.

This service is internal-only. The Ed25519 private key is supplied at runtime
through a secret manager/environment injection and is never returned by an API.
"""
from __future__ import annotations

import hmac
import os
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from galaxy_dna import sign_manifest

app = FastAPI(title="MAL GALAXY DNA Signer", docs_url=None, redoc_url=None, openapi_url=None)


class SignRequest(BaseModel):
    manifest: dict[str, Any]


def _secret(name: str) -> str:
    value = os.getenv(name, "")
    if len(value) < 32:
        raise HTTPException(503, f"{name} is not securely configured")
    return value


@app.get("/health")
def health():
    try:
        _secret("MAL_GALAXY_SIGNER_TOKEN")
        _secret("MAL_GALAXY_DNA_PRIVATE_KEY")
    except HTTPException:
        raise
    return {"status": "ok", "service": "galaxy-dna-signer"}


@app.post("/internal/sign")
def sign_release(data: SignRequest, x_signer_token: str = Header(default="")):
    expected = _secret("MAL_GALAXY_SIGNER_TOKEN")
    if not hmac.compare_digest(x_signer_token, expected):
        raise HTTPException(401, "Invalid signer credential")
    private_key = _secret("MAL_GALAXY_DNA_PRIVATE_KEY")
    try:
        signed = sign_manifest(data.manifest, private_key)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {"manifest": signed}
