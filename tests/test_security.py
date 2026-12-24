import json

import pytest

from lumencad.security import (
    append_audit_event,
    safe_upload_name,
    validate_image_upload,
    verify_audit_log,
)


def test_safe_upload_name_strips_paths_and_unsafe_characters():
    assert safe_upload_name("../../vehicle photo?.png") == "vehicle_photo_.png"


def test_validate_image_upload_checks_signature_size_and_hash():
    payload = b"\x89PNG\r\n\x1a\n" + b"image-data"
    result = validate_image_upload("car.png", payload)
    assert result["format"] == "png"
    assert result["size_bytes"] == len(payload)
    assert len(result["sha256"]) == 64
    with pytest.raises(ValueError):
        validate_image_upload("car.jpg", payload)
    with pytest.raises(ValueError):
        validate_image_upload("car.png", payload, max_bytes=2)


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


def test_audit_refuses_to_append_to_tampered_history(tmp_path):
    path = tmp_path / "audit.jsonl"
    key = "K" * 48
    append_audit_event(path, {"action": "asset.created"}, key)
    row = json.loads(path.read_text().splitlines()[0])
    row["event"]["action"] = "asset.deleted"
    path.write_text(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="failed integrity verification"):
        append_audit_event(path, {"action": "asset.viewed"}, key)
