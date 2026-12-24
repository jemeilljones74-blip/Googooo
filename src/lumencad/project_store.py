"""User-scoped Supabase project repository.

This module is an isolated backend building block. It is not yet wired into the
Streamlit UI. Every client is scoped with a remotely verified access token;
tenant IDs are derived from the verified identity, never from request data.
RLS remains the authoritative database boundary.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable

from .auth_supabase import (
    AuthenticationConfigurationError,
    VerifiedIdentity,
    verify_access_token,
)


class ProjectStoreConfigurationError(RuntimeError):
    pass


class ProjectStoreError(RuntimeError):
    pass


@dataclass(frozen=True)
class UserProjectStore:
    """A Supabase client scoped to one verified user access token."""

    client: Any
    identity: VerifiedIdentity

    @classmethod
    def from_access_token(
        cls,
        access_token: str,
        *,
        client_factory: Callable[[str, str], Any] | None = None,
        identity_verifier: Callable[..., VerifiedIdentity] = verify_access_token,
    ) -> "UserProjectStore":
        identity = identity_verifier(access_token, client_factory=client_factory)
        url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
        key = os.environ.get("SUPABASE_ANON_KEY", "").strip()
        if not url or not key or not url.startswith("https://"):
            raise ProjectStoreConfigurationError(
                "A valid HTTPS Supabase URL and publishable/anon key are required."
            )
        try:
            if client_factory is None:
                from supabase import create_client
                factory = create_client
            else:
                factory = client_factory
            client = factory(url, key)
            # Supabase Python's PostgREST client attaches this JWT to table requests.
            client.postgrest.auth(access_token)
        except Exception as exc:
            raise ProjectStoreError("Could not create a user-scoped Supabase client.") from exc
        return cls(client=client, identity=identity)

    @property
    def owner_id(self) -> str:
        return self.identity.subject

    def list_projects(self) -> list[dict[str, Any]]:
        try:
            response = (
                self.client.table("projects")
                .select("id,project_name,description,status,revision,created_at,updated_at")
                .eq("owner_id", self.owner_id)
                .order("updated_at", desc=True)
                .execute()
            )
            return list(response.data or [])
        except Exception as exc:
            raise ProjectStoreError("Could not list this user's projects.") from exc

    def create_project(self, name: str, description: str = "") -> dict[str, Any]:
        project_name = str(name or "").strip()
        project_description = str(description or "").strip()
        if not 1 <= len(project_name) <= 120:
            raise ValueError("Project name must contain 1–120 characters.")
        if len(project_description) > 2000:
            raise ValueError("Project description must be at most 2,000 characters.")
        try:
            response = (
                self.client.table("projects")
                .insert({
                    "owner_id": self.owner_id,
                    "project_name": project_name,
                    "description": project_description,
                    "status": "draft",
                    "revision": 1,
                })
                .execute()
            )
            rows = list(response.data or [])
            if not rows:
                raise ProjectStoreError("Project creation returned no record.")
            return rows[0]
        except ProjectStoreError:
            raise
        except Exception as exc:
            raise ProjectStoreError("Could not create the project.") from exc

    def update_project(
        self,
        project_id: str,
        *,
        expected_revision: int,
        name: str | None = None,
        description: str | None = None,
        status: str | None = None,
    ) -> dict[str, Any]:
        """Optimistic update: stale revisions fail rather than silently overwrite."""
        if not project_id or len(str(project_id)) > 64:
            raise ValueError("A valid project ID is required.")
        if not isinstance(expected_revision, int) or expected_revision < 1:
            raise ValueError("Expected revision must be a positive integer.")
        allowed_statuses = {"draft", "in_review", "customer_accepted", "archived"}
        changes: dict[str, Any] = {}
        if name is not None:
            value = str(name).strip()
            if not 1 <= len(value) <= 120:
                raise ValueError("Project name must contain 1–120 characters.")
            changes["project_name"] = value
        if description is not None:
            value = str(description).strip()
            if len(value) > 2000:
                raise ValueError("Project description must be at most 2,000 characters.")
            changes["description"] = value
        if status is not None:
            if status not in allowed_statuses:
                raise ValueError("Unsupported project status.")
            changes["status"] = status
        if not changes:
            raise ValueError("At least one project field must be changed.")
        changes["revision"] = expected_revision + 1
        try:
            response = (
                self.client.table("projects")
                .update(changes)
                .eq("id", str(project_id))
                .eq("owner_id", self.owner_id)
                .eq("revision", expected_revision)
                .execute()
            )
            rows = list(response.data or [])
            if not rows:
                raise ProjectStoreError(
                    "Project was not updated: it may not belong to this account or its revision is stale."
                )
            return rows[0]
        except ProjectStoreError:
            raise
    
    def list_project_events(self, project_id: str) -> list[dict[str, Any]]:
        """List event records for a project; RLS enforces ownership."""
        try:
            response = (
                self.client.table("project_events")
                .select("project_revision,event_type,event_data,created_at")
                .eq("project_id", str(project_id))
                .eq("owner_id", self.owner_id)
                .order("project_revision")
                .execute()
            )
            return list(response.data or [])
        except Exception as exc:
            raise ProjectStoreError("Could not list this project's history.") from exc

        except Exception as exc:
            raise ProjectStoreError("Could not update the project.") from exc
