"""Private Supabase Storage operations scoped to a remotely verified user."""
from __future__ import annotations

import mimetypes
import re
import uuid
from dataclasses import dataclass
from typing import Any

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


@dataclass(frozen=True)
class StoredObject:
    object_key: str
    size_bytes: int
    content_type: str


class PrivateProjectStorage:
    """All object keys are constructed from verified identity and random IDs."""

    def __init__(self, store: UserProjectStore):
        self._store = store

    def upload(self, project_id: str, filename: str, data: bytes,
               content_type: str | None = None) -> StoredObject:
        if not isinstance(data, bytes) or not data or len(data) > MAX_OBJECT_BYTES:
            raise ValueError("File must be non-empty and no larger than 100 MiB.")
        if not re.fullmatch(r"[0-9a-fA-F-]{36}", str(project_id or "")):
            raise ValueError("A valid project UUID is required.")
        # Confirm project ownership before accepting an object for it.
        rows = (self._store.client.table("projects").select("id")
                .eq("id", project_id).eq("owner_id", self._store.owner_id).execute().data or [])
        if not rows:
            raise ProjectStoreError("Project not found for this account.")
        extension = "." + str(filename or "").rsplit(".", 1)[-1].lower() if "." in str(filename or "") else ""
        if extension not in _ALLOWED:
            raise ValueError("This file type is not allowed.")
        detected = content_type or mimetypes.guess_type("file" + extension)[0] or "application/octet-stream"
        if detected not in _ALLOWED[extension]:
            raise ValueError("File content type does not match the allowed file type.")
        key = f"{self._store.owner_id}/projects/{project_id}/assets/{uuid.uuid4().hex}{extension}"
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
