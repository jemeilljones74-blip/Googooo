"""Tenant-scoped Supabase project repository. RLS is the authoritative boundary."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable

from .auth_supabase import VerifiedIdentity, verify_access_token


class ProjectStoreConfigurationError(RuntimeError):
    pass


class ProjectStoreError(RuntimeError):
    pass


@dataclass(frozen=True)
class UserProjectStore:
    client: Any
    identity: VerifiedIdentity
    access_token: str = ""

    @classmethod
    def from_access_token(cls, access_token: str, *,
                          client_factory: Callable[[str, str], Any] | None = None,
                          identity_verifier: Callable[..., VerifiedIdentity] = verify_access_token
                          ) -> "UserProjectStore":
        identity = identity_verifier(access_token, client_factory=client_factory)
        url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
        key = os.environ.get("SUPABASE_ANON_KEY", "").strip()
        if not url.startswith("https://") or not key:
            raise ProjectStoreConfigurationError("Configure HTTPS SUPABASE_URL and SUPABASE_ANON_KEY.")
        try:
            if client_factory is None:
                from supabase import create_client
                factory = create_client
            else:
                factory = client_factory
            client = factory(url, key)
            client.postgrest.auth(access_token)
            return cls(client, identity, access_token)
        except Exception as exc:
            raise ProjectStoreError("Could not create a user-scoped Supabase client.") from exc

    @property
    def owner_id(self) -> str:
        return self.identity.subject

    def get_entitlement(self):
        """Resolve plan only from the authenticated account's server-written subscription row."""
        from .entitlements import Entitlement, Plan

        try:
            response = (self.client.table("billing_subscriptions")
                .select("plan,status")
                .eq("user_id", self.owner_id).limit(1).execute())
            rows = list(response.data or [])
        except Exception as exc:
            # A missing/unavailable billing table must never unlock paid features.
            return Entitlement(
                account_id=self.owner_id, plan=Plan.FREE, active=True,
                source="trusted_billing_adapter",
            )
        if not rows:
            return Entitlement(
                account_id=self.owner_id, plan=Plan.FREE, active=True,
                source="trusted_billing_adapter",
            )
        row = rows[0]
        if row.get("status") not in {"active", "trialing"}:
            return Entitlement(
                account_id=self.owner_id, plan=Plan.FREE, active=True,
                source="trusted_billing_adapter",
            )
        try:
            plan = Plan(row.get("plan"))
        except ValueError:
            plan = Plan.FREE
        return Entitlement(
            account_id=self.owner_id, plan=plan, active=True,
            source="trusted_billing_adapter",
        )

    def list_projects(self) -> list[dict[str, Any]]:
        try:
            response = (self.client.table("projects")
                .select("id,project_name,description,status,revision,created_at,updated_at")
                .eq("owner_id", self.owner_id).order("updated_at", desc=True).execute())
            return list(response.data or [])
        except Exception as exc:
            raise ProjectStoreError("Could not list this account's projects.") from exc

    def create_project(self, name: str, description: str = "") -> dict[str, Any]:
        name, description = str(name or "").strip(), str(description or "").strip()
        if not 1 <= len(name) <= 120:
            raise ValueError("Project name must contain 1–120 characters.")
        if len(description) > 2000:
            raise ValueError("Project description must be at most 2,000 characters.")
        try:
            response = (self.client.table("projects").insert({
                "owner_id": self.owner_id, "project_name": name,
                "description": description, "status": "draft", "revision": 1,
            }).execute())
            rows = list(response.data or [])
            if not rows:
                raise ProjectStoreError("Project creation returned no record.")
            return rows[0]
        except ProjectStoreError:
            raise
        except Exception as exc:
            raise ProjectStoreError("Could not create the project.") from exc

    def update_project(self, project_id: str, *, expected_revision: int,
                       name: str | None = None, description: str | None = None,
                       status: str | None = None) -> dict[str, Any]:
        if not project_id or len(str(project_id)) > 64:
            raise ValueError("A valid project ID is required.")
        if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 1:
            raise ValueError("Expected revision must be a positive integer.")
        changes: dict[str, Any] = {}
        if name is not None:
            name = str(name).strip()
            if not 1 <= len(name) <= 120:
                raise ValueError("Project name must contain 1–120 characters.")
            changes["project_name"] = name
        if description is not None:
            description = str(description).strip()
            if len(description) > 2000:
                raise ValueError("Project description must be at most 2,000 characters.")
            changes["description"] = description
        if status is not None:
            if status not in {"draft", "in_review", "customer_accepted", "archived"}:
                raise ValueError("Unsupported project status.")
            changes["status"] = status
        if not changes:
            raise ValueError("At least one project field must be changed.")
        changes["revision"] = expected_revision + 1
        try:
            response = (self.client.table("projects").update(changes)
                .eq("id", str(project_id)).eq("owner_id", self.owner_id)
                .eq("revision", expected_revision).execute())
            rows = list(response.data or [])
            if not rows:
                raise ProjectStoreError("Project not updated: it may be foreign or its revision is stale.")
            return rows[0]
        except ProjectStoreError:
            raise
        except Exception as exc:
            raise ProjectStoreError("Could not update the project.") from exc

    def list_project_events(self, project_id: str) -> list[dict[str, Any]]:
        try:
            response = (self.client.table("project_events")
                .select("project_revision,event_type,event_data,created_at")
                .eq("project_id", str(project_id)).eq("owner_id", self.owner_id)
                .order("project_revision").execute())
            return list(response.data or [])
        except Exception as exc:
            raise ProjectStoreError("Could not list this project's history.") from exc
