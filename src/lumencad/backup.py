"""Validation for portable LUMEN CAD project backup archives."""
from __future__ import annotations

import hashlib
import json
import re
import zipfile
from io import BytesIO

from lumencad.project_dna import canonical_json, sha256_hex, verify_manifest

FORMAT = "LUMEN-CAD-project-backup-v1"
MANIFEST_NAME = "LUMEN-CAD-backup-manifest.json"
SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]{0,119}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
MAX_ARCHIVE_BYTES = 50 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_ARTIFACT_BYTES = 25 * 1024 * 1024
MAX_ARTIFACTS = 100


def inspect_backup(payload: bytes, trusted_public_key_b64: str | None = None) -> dict:
    """Validate archive structure, metadata, sizes and every artifact digest."""
    if not isinstance(payload, bytes) or not payload or len(payload) > MAX_ARCHIVE_BYTES:
        raise ValueError("Backup file is empty or exceeds the 50 MB upload limit.")
    try:
        archive = zipfile.ZipFile(BytesIO(payload), "r")
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError("The selected file is not a valid ZIP backup.") from exc

    with archive:
        infos = archive.infolist()
        if len(infos) < 2 or len(infos) > MAX_ARTIFACTS + 1:
            raise ValueError("Backup must contain 1–100 artifacts and one manifest.")
        names = [item.filename for item in infos]
        if len(names) != len(set(names)) or MANIFEST_NAME not in names:
            raise ValueError("Backup contains duplicate entries or is missing its manifest.")
        if any(item.is_dir() or "/" in item.filename or "\\" in item.filename for item in infos):
            raise ValueError("Folder paths and directory entries are not allowed in a backup.")
        manifest_info = next(item for item in infos if item.filename == MANIFEST_NAME)
        if manifest_info.file_size > 1024 * 1024:
            raise ValueError("Backup manifest is too large.")
        try:
            manifest = json.loads(archive.read(MANIFEST_NAME).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Backup manifest is not valid UTF-8 JSON.") from exc

        if not isinstance(manifest, dict) or manifest.get("format") != FORMAT:
            raise ValueError("Unsupported LUMEN CAD backup format.")
        project = manifest.get("project")
        artifacts = manifest.get("artifacts")
        if not isinstance(project, dict) or not isinstance(artifacts, list):
            raise ValueError("Backup manifest is missing project or artifact metadata.")

        dna_verified = False
        project_dna = manifest.get("project_dna")
        if project_dna is not None:
            if not trusted_public_key_b64:
                raise ValueError("This backup has a signed Project DNA manifest, but no trusted public key is configured.")
            verify_manifest(project_dna, trusted_public_key_b64)
            if project_dna.get("project", {}).get("id") != project.get("id"):
                raise ValueError("Project DNA identity does not match the backup project.")
            if project_dna.get("project", {}).get("title") != project.get("title"):
                raise ValueError("Project DNA title does not match the backup project.")
            dna_artifacts = project_dna.get("artifacts")
            if not isinstance(dna_artifacts, list):
                raise ValueError("Project DNA artifact inventory is invalid.")
            if project_dna.get("artifact_set_sha256") != sha256_hex(canonical_json(dna_artifacts)):
                raise ValueError("Project DNA artifact-set digest does not match.")
            expected_dna = sorted(
                [{"id": item.get("id"), "name": item.get("name"),
                  "content_type": item.get("content_type"), "size_bytes": item.get("size_bytes"),
                  "sha256": item.get("sha256")} for item in artifacts if isinstance(item, dict)],
                key=lambda item: item["id"] or "",
            )
            actual_dna = sorted(
                [{"id": item.get("id"), "name": item.get("name"),
                  "content_type": item.get("content_type"), "size_bytes": item.get("size_bytes"),
                  "sha256": item.get("sha256")} for item in dna_artifacts if isinstance(item, dict)],
                key=lambda item: item["id"] or "",
            )
            if len(actual_dna) != len(dna_artifacts) or actual_dna != expected_dna:
                raise ValueError("Project DNA artifact inventory does not match the backup manifest.")
            dna_verified = True
        title = project.get("title")
        if not isinstance(title, str) or not title.strip() or len(title) > 140:
            raise ValueError("Backup project title is invalid.")
        if not 1 <= len(artifacts) <= MAX_ARTIFACTS:
            raise ValueError("Backup must contain between 1 and 100 artifacts.")

        expected_names = {MANIFEST_NAME}
        restored = []
        total = 0
        for item in artifacts:
            if not isinstance(item, dict):
                raise ValueError("Backup contains invalid artifact metadata.")
            name = item.get("name")
            content_type = item.get("content_type")
            size = item.get("size_bytes")
            digest = item.get("sha256")
            if (not isinstance(name, str) or not SAFE_NAME.fullmatch(name)
                    or name in {".", ".."} or name in expected_names):
                raise ValueError("Backup contains an unsafe or duplicate artifact name.")
            if not isinstance(content_type, str) or not content_type.strip() or len(content_type) > 160:
                raise ValueError(f"Invalid content type for {name}.")
            if isinstance(size, bool) or not isinstance(size, int) or not 0 <= size <= MAX_ARTIFACT_BYTES:
                raise ValueError(f"Invalid or oversized artifact: {name}.")
            if not isinstance(digest, str) or not SHA256.fullmatch(digest):
                raise ValueError(f"Invalid SHA-256 metadata for {name}.")
            expected_names.add(name)
            info = archive.getinfo(name)
            if info.file_size != size:
                raise ValueError(f"Artifact size does not match the manifest: {name}.")
            total += size
            if total > MAX_TOTAL_BYTES:
                raise ValueError("Combined artifact data exceeds the 100 MB restore limit.")
            data = archive.read(name)
            if len(data) != size:
                raise ValueError(f"Decompressed artifact size mismatch for {name}.")
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"SHA-256 verification failed for {name}.")
            restored.append((name, data, content_type))

        if set(names) != expected_names:
            raise ValueError("ZIP contains files not listed in the backup manifest.")
        return {"title": title.strip(), "artifacts": restored, "artifact_count": len(restored), "dna_verified": dna_verified}
