import base64
import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from lumencad.dna_launch_guardian import CheckState, cad_manufacturing_checks
from lumencad.project_dna import sign_manifest
from lumencad.recovery import prepare_recovery_copy, verify_recovery_copy
from lumencad.storage import ProjectStore


def _key_pair():
    private = Ed25519PrivateKey.generate()
    private_raw = private.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_raw = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return base64.b64encode(private_raw).decode(), base64.b64encode(public_raw).decode()


def _signed_latest_revision(store, project_id, private_key_b64):
    revision = store.read_latest_revision("issuer", "subject", project_id)
    return sign_manifest(revision["manifest"], private_key_b64)


def test_cad_gate_distinguishes_missing_from_rejected_evidence():
    incomplete = cad_manufacturing_checks({
        "calibration": {"scale_is_independently_verified": None, "reference_count": None},
        "calculation_feedback": {"extrusion_depth_is_measured": None},
        "contours_review": {"approved": None},
        "geometry_validation": {"valid": None},
    })
    assert incomplete.status == "BLOCKED_INCOMPLETE"
    assert incomplete.release_allowed is False
    assert "real_world_scale" in incomplete.unknown_required

    rejected = cad_manufacturing_checks({
        "calibration": {"scale_is_independently_verified": False, "reference_count": 1},
        "calculation_feedback": {"extrusion_depth_is_measured": False},
        "contours_review": {"approved": False},
        "geometry_validation": {"valid": False},
    })
    assert rejected.status == "BLOCKED_FAILURE"
    assert rejected.release_allowed is False
    assert "real_world_scale" in rejected.failed_required
    assert "contour_review" in rejected.failed_required


def test_cad_gate_accepts_only_complete_verified_evidence():
    result = cad_manufacturing_checks({
        "calibration": {"scale_is_independently_verified": True, "reference_count": 2},
        "calculation_feedback": {"extrusion_depth_is_measured": True},
        "contours_review": {"approved": True},
        "geometry_validation": {"valid": True},
    })
    assert result.status == "VERIFIED"
    assert result.release_allowed is True
    assert result.checks_passed == 5
    assert len(result.evidence_sha256) == 64


def test_six_contour_unscaled_pipeline_report_is_not_manufacturing_ready():
    report = {
        "processing": {"contours_extracted": 6},
        "calibration": {"status": "uncalibrated", "scale_is_independently_verified": False,
                        "reference_count": 0},
        "calculation_feedback": {"extrusion_depth_mm_user_input": 5.0,
                                 "extrusion_depth_is_measured": False},
        "contours_review": {"approved": None},
        "geometry_validation": {"valid": None},
        "hidden_geometry_inferred": False,
    }
    decision = cad_manufacturing_checks(report)
    assert decision.release_allowed is False
    assert decision.status == "BLOCKED_FAILURE"
    assert "measured_extrusion_depth" in decision.failed_required
    assert json.loads(json.dumps(decision.to_dict()))["release_allowed"] is False


def test_recovery_copy_is_signed_verified_and_never_overwrites_source(tmp_path):
    store = ProjectStore(tmp_path)
    project_id = store.create_project("issuer", "subject", "Trusted source")
    store.add_artifact("issuer", "subject", project_id, "part.stl", b"mesh-bytes", "model/stl")
    private_key_b64, public_key_b64 = _key_pair()
    signed = _signed_latest_revision(store, project_id, private_key_b64)

    prepared = prepare_recovery_copy(
        store, "issuer", "subject", project_id, signed, public_key_b64
    )
    verified = verify_recovery_copy(prepared["archive_bytes"], public_key_b64)

    assert prepared["report"]["status"] == "VERIFIED_COPY_READY_FOR_SEPARATE_RESTORE"
    assert prepared["report"]["source_modified"] is False
    assert prepared["report"]["restore_performed"] is False
    assert verified["status"] == "VERIFIED"
    assert verified["dna_verified"] is True
    assert len(store.list_projects("issuer", "subject")) == 1
    assert store.read_latest_revision("issuer", "subject", project_id)["id"] == signed["revision"]["id"]


def test_recovery_copy_rejects_untrusted_key_and_corrupt_source(tmp_path):
    store = ProjectStore(tmp_path)
    project_id = store.create_project("issuer", "subject", "Trusted source")
    artifact_id = store.add_artifact("issuer", "subject", project_id, "part.stl", b"mesh-bytes", "model/stl")
    private_key_b64, public_key_b64 = _key_pair()
    _, untrusted_public_key_b64 = _key_pair()
    signed = _signed_latest_revision(store, project_id, private_key_b64)

    with pytest.raises(ValueError, match="not trusted"):
        prepare_recovery_copy(store, "issuer", "subject", project_id, signed, untrusted_public_key_b64)

    with store._connect() as db:
        row = db.execute("SELECT storage_name FROM artifacts WHERE id = ?", (artifact_id,)).fetchone()
    (store.blob_root / row["storage_name"]).write_bytes(b"tampered")
    with pytest.raises((IOError, ValueError), match="integrity|does not match"):
        prepare_recovery_copy(store, "issuer", "subject", project_id, signed, public_key_b64)
