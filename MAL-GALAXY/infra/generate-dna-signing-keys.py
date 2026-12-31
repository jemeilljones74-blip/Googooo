#!/usr/bin/env python3
"""Generate local GALAXY DNA signing secrets; never prints private material."""
import base64
import os
import secrets
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

root = Path(__file__).resolve().parents[1]
private_file = root / ".env.signer"
public_file = root / ".env.public"
if private_file.exists() or public_file.exists():
    raise SystemExit("Refusing to overwrite existing DNA key files.")

key = Ed25519PrivateKey.generate()
private = key.private_bytes(
    serialization.Encoding.Raw,
    serialization.PrivateFormat.Raw,
    serialization.NoEncryption(),
)
public = key.public_key().public_bytes(
    serialization.Encoding.Raw,
    serialization.PublicFormat.Raw,
)
token = secrets.token_urlsafe(48)
private_file.write_text(
    "MAL_GALAXY_DNA_PRIVATE_KEY=" + base64.b64encode(private).decode() + "\n"
    + "MAL_GALAXY_SIGNER_TOKEN=" + token + "\n",
    encoding="utf-8",
)
public_file.write_text(
    "MAL_GALAXY_DNA_PUBLIC_KEY=" + base64.b64encode(public).decode() + "\n",
    encoding="utf-8",
)
os.chmod(private_file, 0o600)
os.chmod(public_file, 0o600)
print("Created local DNA signer secrets with restrictive permissions.")
print("Private key is stored only in MAL-GALAXY/.env.signer.")
print("Public key is stored in MAL-GALAXY/.env.public.")
print("Back up the private key securely before production use.")
