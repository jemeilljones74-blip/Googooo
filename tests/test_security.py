import io
import json

import pytest
from PIL import Image

from lumencad.security import (
    append_audit_event,
    safe_upload_name,
    validate_image_upload,
    verify_audit_log,
)


def png_bytes(size=(3, 2)):
    output = io.BytesIO()
    Image.new("RGB", size, color=(12, 34, 56)).save(output, format="PNG")
    return output.getvalue()


def test_safe_upload_name_strips_paths_and_unsafe_characters():
    assert safe_upload_name("../../vehicle photo?.png") == "vehicle_photo_.png"


def test_validate_image_upload_checks_signature_size_dimensions_and_hash():
    payload = png_bytes()
    result = validate_image_upload("car.png", payload)
    assert result["format"] == "png"
    assert result["width_px"] == 3
    assert result["height_px"] == 2
    assert result["pixel_count"] == 6
    assert result["size_bytes"] == len(payload)
    assert len(result["sha256"]) == 64
    with pytest.raises(ValueError):
        validate_image_upload("car.jpg", payload)
    with pytest.raises(ValueError):
        validate_image_upload("car.png", payload, max_bytes=2)
    with pytest.raises(ValueError, match="pixel safety limit"):
        validate_image_upload("car.png", payload, max_pixels=5)


def test_validate_image_upload_rejects_header_only_or_corrupt_payload():
    payload = b"\x89PNG\r\n\x1a\n" + b"not-a-real-png"
    with pytest.raises(ValueError, match="valid, safely decodable"):
        validate_image_upload("car.png", payload)


def test_validate_image_upload_rejects_format_mismatch():
    payload = png_bytes()
    with pytest.raises(ValueError, match="signature does not match"):
        validate_image_upload("car.jpg", payload)


def test_hmac_audit_log_chain_and_tamper_detection(tmp_path):
    path = tmp_path / "audit.jsonl"
    key = "K" * 48
    append_audit_event(path, {"action": "asset.created", "asset_id": "ASSET-001"}, key)
    append_audit_event(path, {"action": "asset.viewed", "asset_id": "ASSET-001"}, key)
    assert verify_audit_log(path, key)
    rows = path.read_text().splitlines()
    changed = json.loads(rows[0])
    changed["event"]["asset_id"] = "ASSET-999"
    rows[0] = json.dumps(changed)
    path.write_text("\n".join(rows) + "\n")
    assert not verify_audit_log(path, key)


def test_audit_requires_external_strong_key(tmp_path):
    with pytest.raises(RuntimeError):
        append_audit_event(tmp_path / "audit.jsonl", {"action": "test"}, key=None)
    with pytest.raises(ValueError):
        append_audit_event(tmp_path / "audit.jsonl", {"action": "test"}, key="short")
