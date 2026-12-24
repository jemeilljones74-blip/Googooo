"""Private Supabase Storage operations scoped to a remotely verified user.

This validates basic file signatures and rejects active SVG content. It is not
malware scanning; untrusted files must still pass quarantine/scanning before
any automated parsing or conversion in production.
"""
from __future__ import annotations

import json
import mimetypes
import re
import uuid
from dataclasses import dataclass

from .project_store import ProjectStoreError, UserProjectStore

BUCKET = "lumen-cad-private"
MAX_OBJECT_BYTES = 100 * 1024 * 1024
_ALLOWED = {
    ".png": {"image/png"},
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
    ".webp": {"image/webp"},
    ".stl": {"model/stl", "application/sla", "application/octet-stream"},
    ".obj": {"model/obj", "text/plain", "application/octet-stream"},
    ".zip": {"application/zip", "application/x-zip-compressed"},
    ".scad": {"text/plain", "application/octet-stream"},
    ".svg": {"image/svg+xml"},
    ".json": {"application/json"},
}
_TEXT_EXTENSIONS = {".obj", ".scad", ".svg"}


@dataclass(frozen=True)
class StoredObject:
    object_key: str
    size_bytes: int
    content_type: str


def _validate_payload(extension: str, data: bytes) -> None:
    """Reject obvious extension/signature mismatches before storage."""
    if extension == ".png" and not data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
        raise ValueError("PNG signature is invalid.")
    if extension in {".jpg", ".jpeg"} and not data.startswith(b"\\xff\\xd8\\xff"):
        raise ValueError("JPEG signature is invalid.")
    if extension == ".webp" and not (data.startswith(b"RIFF") and data[8:12] == b"WEBP"):
        raise ValueError("WebP signature is invalid.")
    if extension == ".zip" and not data.startswith((b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")):
        raise ValueError("ZIP signature is invalid.")
    if extension == ".json":
        try:
            json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("JSON file is not valid UTF-8 JSON.") from exc
    if extension in _TEXT_EXTENSIONS:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("Text-based CAD files must be UTF-8.") from exc
        if "\\x00" in text:
            raise ValueError("Text-based CAD files cannot contain NUL bytes.")
        if extension == ".svg":
            lowered = text.lower()
            if any(token in lowered for token in ("<script", "<foreignobject", "<!entity", "<!doctype")):
                raise ValueError("SVG contains active or external document content.")
            if re.search(r"\\son[a-z]+\\s*=", lowered) or re.search(r"(?:href|src)\\s*=\\s*[\"']\\s*(?:https?:|javascript:|data:)", lowered):
                raise ValueError("SVG contains an active event or external resource reference.")
    if extension == ".stl":
        # ASCII STL begins with 'solid'; binary STL has an 80-byte header and
        # a 4-byte triangle count. Full structural validation occurs downstream.
        if not data.lstrip().lower().startswith(b"solid") and len(data) < 84:
            raise ValueError("STL payload is too short to be a valid binary STL.")
    if extension == ".obj" and not data.strip():
        raise ValueError("OBJ file is empty.")


class PrivateProjectStorage:
    """All object keys are constructed from verified identity and random IDs."""

    def __init__(self, store: UserProjectStore):
        self._store = store

    def upload(self, project_id: str, filename: str, data: bytes,
               content_type: str | None = None) -> StoredObject:
        if not isinstance(data, bytes) or not data or len(data) > MAX_OBJECT_BYTES:
            raise ValueError("File must be non-empty and no larger than 100 MiB.")
        try:
            normalized_project_id = str(uuid.UUID(str(project_id)))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("A valid project UUID is required.") from exc
        if normalized_project_id != str(project_id).lower():
            raise ValueError("Project UUID must use canonical formatting.")
        safe_name = str(filename or "").replace("\\\\", "/").rsplit("/", 1)[-1]
        extension = "." + safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
        if extension not in _ALLOWED:
            raise ValueError("This file type is not allowed.")
        detected = content_type or mimetypes.guess_type("file" + extension)[0] or "application/octet-stream"
        if detected not in _ALLOWED[extension]:
            raise ValueError("File content type does not match the allowed file type.")
        _validate_payload(extension, data)
        # Verify project ownership through the authenticated user's client.
        rows = (self._store.client.table("projects").select("id")
                .eq("id", normalized_project_id).eq("owner_id", self._store.owner_id).execute().data or [])
        if not rows:
            raise ProjectStoreError("Project not found for this account.")
        key = f"{self._store.owner_id}/projects/{normalized_project_id}/assets/{uuid.uuid4().hex}{extension}"
        try:
            self._store.client.storage.from_(BUCKET).upload(
                key, data, file_options={"content-type": detected, "upsert": "false"}
            )
            return StoredObject(key, len(data), detected)
        except Exception as exc:
            raise ProjectStoreError("Private file upload failed.") from exc

    def create_download_url(self, object_key: str, expires_in: int = 120) -> str:
        prefix = f"{self._store.owner_id}/projects/"
        if not isinstance(object_key, str) or not object_key.startswith(prefix) or ".." in object_key.split("/"):
            raise ProjectStoreError("Object does not belong to this account.")
        if not 30 <= int(expires_in) <= 600:
            raise ValueError("Signed URL lifetime must be between 30 and 600 seconds.")
        try:
            response = self._store.client.storage.from_(BUCKET).create_signed_url(object_key, int(expires_in))
            url = response.get("signedURL") or response.get("signedUrl")
            if not url:
                raise ProjectStoreError("Storage did not return a signed URL.")
            return url
        except ProjectStoreError:
            raise
        except Exception as exc:
            raise ProjectStoreError("Could not create a private download link.") from exc
