"""DNA Recovery Planner: signed-manifest verified, non-destructive recovery copies.

This module stages verified artifact copies in a separate directory. It never
overwrites the source, changes production files, or promotes recovered content.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Mapping

from lumencad.project_dna import verify_manifest


def _safe_child(root: Path, name: str) -> Path:
    candidate = (root / name).resolve()
    if candidate == root or root not in candidate.parents:
        raise ValueError("Artifact path escapes its designated root")
    return candidate


def prepare_recovery_copy(
    *,
    manifest: Mapping,
    trusted_public_key_b64: str,
    source_root: str | Path,
    quarantine_root: str | Path,
    source_paths: Mapping[str, str],
) -> dict:
    """Verify signed manifest and stage byte-for-byte copies in a new quarantine.

    source_paths maps manifest artifact IDs to relative paths beneath source_root.
    Any mismatch aborts the entire staging operation and removes the partial copy.
    """
    if not verify_manifest(manifest, trusted_public_key_b64):
        raise ValueError("Trusted Project DNA signature verification failed")
    if not isinstance(source_paths, Mapping):
        raise TypeError("source_paths must map artifact IDs to relative paths")

    src_root = Path(source_root).resolve(strict=True)
    q_root = Path(quarantine_root).resolve()
    q_root.mkdir(parents=True, exist_ok=True)
    if src_root == q_root or src_root in q_root.parents or q_root in src_root.parents:
        raise ValueError("Source and quarantine roots must be separate")
    stage = q_root / ("recovery-" + str(uuid.uuid4()))
    stage.mkdir(mode=0o700)
    records = []
    try:
        artifacts = manifest.get("artifacts", [])
        expected_ids = {a["id"] for a in artifacts}
        if set(source_paths) != expected_ids:
            raise ValueError("Source path set must exactly match signed manifest artifacts")
        for artifact in artifacts:
            artifact_id = artifact["id"]
            rel = Path(source_paths[artifact_id])
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("Source paths must be relative and cannot traverse directories")
            source = _safe_child(src_root, str(rel))
            if source.is_symlink() or not source.is_file():
                raise ValueError("Every source artifact must be a regular file")
            payload = source.read_bytes()
            digest = hashlib.sha256(payload).hexdigest()
            if len(payload) != artifact["size_bytes"] or digest != artifact["sha256"]:
                raise ValueError(f"Source artifact failed signed-manifest verification: {artifact_id}")
            # Use a generated filename, never a user-controlled path.
            target = stage / (uuid.uuid4().hex + ".artifact")
            with target.open("xb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            records.append({
                "artifact_id": artifact_id,
                "staged_name": target.name,
                "size_bytes": len(payload),
                "sha256": digest,
                "status": "VERIFIED_COPY",
            })
        report = {
            "schema": "LUMEN-DNA-recovery-copy-v1",
            "mode": "QUARANTINE_COPY_ONLY",
            "status": "STAGED_FOR_REVIEW",
            "manifest_revision_id": manifest["revision"]["id"],
            "manifest_signature_verified": True,
            "artifact_count": len(records),
            "artifacts": records,
            "promotion_performed": False,
            "source_modified": False,
            "review_required": True,
        }
        encoded = json.dumps(report, sort_keys=True, separators=(",", ":"))
        (stage / "recovery-report.json").write_text(encoded, encoding="utf-8")
        return {**report, "quarantine_path": str(stage)}
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise
