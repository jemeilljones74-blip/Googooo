"""Security primitives for LUMEN asset and inventory workflows.

Audit-chain keys must be supplied by a secret manager or environment variable;
never commit them or store them beside the audit log.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import time
from pathlib import Path
from typing import Any

MAX_IMAGE_BYTES = 25 * 1024 * 1024
_IMAGE_SIGNATURES = {
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".bmp": (b"BM",),
    ".tif": (b"II*\x00", b"MM\x00*"),
    ".tiff": (b"II*\x00", b"MM\x00*"),
}


def safe_upload_name(filename: str) -> str:
    """Return a basename-only safe display/storage name."""
    name = Path(filename.replace("\\", "/")).name
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    if not name or name in {".", ".."}:
        raise ValueError("Invalid upload filename")
    return name[:160]


def validate_image_upload(filename: str, payload: bytes,
                          max_bytes: int = MAX_IMAGE_BYTES) -> dict[str, Any]:
    """Validate extension, size and basic file signature before image processing."""
    name = safe_upload_name(filename)
    suffix = Path(name).suffix.lower()
    if suffix not in _IMAGE_SIGNATURES:
        raise ValueError("Unsupported image format")
    if not payload:
        raise ValueError("Empty upload")
    if len(payload) > max_bytes:
        raise ValueError(f"Upload exceeds {max_bytes} byte limit")
    if not any(payload.startswith(sig) for sig in _IMAGE_SIGNATURES[suffix]):
        raise ValueError("File signature does not match the declared image format")
    return {
        "safe_name": name,
        "format": suffix.lstrip("."),
        "size_bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def append_audit_event(log_path: str | Path, event: dict[str, Any],
                       key: str | bytes | None = None) -> dict[str, Any]:
    """Append a tamper-evident HMAC-linked audit event.

    The key must come from an external secret manager/environment. The log is
    tamper-evident, not immutable: production deployments should ship it to
    separately administered append-only storage.
    """
    secret = key if key is not None else os.environ.get("LUMEN_AUDIT_HMAC_KEY")
    if not secret:
        raise RuntimeError("LUMEN_AUDIT_HMAC_KEY is required for audit logging")
    secret_bytes = secret.encode("utf-8") if isinstance(secret, str) else secret
    if len(secret_bytes) < 32:
        raise ValueError("Audit HMAC key must contain at least 32 bytes")
    path = Path(log_path)
    previous = "GENESIS"
    if path.exists():
        # Never extend a chain whose existing history fails verification.
        # Otherwise a new valid-looking tail could conceal earlier tampering.
        if not verify_audit_log(path, secret_bytes):
            raise ValueError("Existing audit log failed integrity verification; refusing to append.")
        lines = path.read_text(encoding="utf-8").splitlines()
        if lines:
            previous = json.loads(lines[-1])["hmac"]
    record = {
        "timestamp_utc": time.time(),
        "previous_hmac": previous,
        "event": event,
    }
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    record["hmac"] = hmac.new(secret_bytes, canonical.encode("utf-8"), hashlib.sha256).hexdigest()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    return record


def verify_audit_log(log_path: str | Path, key: str | bytes) -> bool:
    """Verify each event's HMAC and predecessor link."""
    secret_bytes = key.encode("utf-8") if isinstance(key, str) else key
    if len(secret_bytes) < 32:
        raise ValueError("Audit HMAC key must contain at least 32 bytes")
    path = Path(log_path)
    if not path.exists():
        return True
    previous = "GENESIS"
    for line in path.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        supplied = record.pop("hmac")
        if record.get("previous_hmac") != previous:
            return False
        canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        expected = hmac.new(secret_bytes, canonical.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(supplied, expected):
            return False
        previous = supplied
    return True
