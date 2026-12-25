"""Non-financial LUMEN CAD offer catalog and project-request domain records.

This module deliberately contains no prices, payment methods, checkout logic,
or paid-entitlement mutation. Requests track requested work only.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Literal
import uuid

RequestStatus = Literal[
    "draft", "submitted", "accepted", "in_progress", "delivered", "cancelled"
]

CATALOG_VERSION = "1.0"

@dataclass(frozen=True)
class Offer:
    key: str
    name: str
    offer_type: Literal["free", "one_time", "subscription", "contract"]
    summary: str
    availability: Literal["available", "not_purchasable", "sales_led"]
    limitations: tuple[str, ...]

OFFER_CATALOG: dict[str, Offer] = {
    "explorer": Offer(
        "explorer", "Explorer", "free",
        "Limited evaluation workflow and preview.",
        "available",
        ("Evaluation scope only; feature limits must match the deployed application.",),
    ),
    "project_package": Offer(
        "project_package", "Project Engineering Package", "one_time",
        "Reviewed, identified project deliverable with provenance files.",
        "not_purchasable",
        ("Offer definition only; paid checkout and paid delivery are not enabled.",),
    ),
    "studio_monthly": Offer(
        "studio_monthly", "Studio", "subscription",
        "Professional capacity and advanced workflows only as shipped.",
        "not_purchasable",
        ("Do not advertise capabilities that are not deployed and tested.",),
    ),
    "enterprise_contract": Offer(
        "enterprise_contract", "Enterprise", "contract",
        "Contract-defined seats, capabilities, and support when staffed.",
        "sales_led",
        ("Requires a separately reviewed commercial agreement.",),
    ),
}

_ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "draft": {"submitted", "cancelled"},
    "submitted": {"accepted", "cancelled"},
    "accepted": {"in_progress", "cancelled"},
    "in_progress": {"delivered", "cancelled"},
    "delivered": set(),
    "cancelled": set(),
}

@dataclass(frozen=True)
class ProjectRequest:
    """Non-financial request linking an authenticated owner, project and offer."""

    request_id: str
    owner_key: str
    project_id: str
    offer_key: str
    catalog_version: str
    deliverables: tuple[str, ...]
    status: RequestStatus
    created_at: str
    updated_at: str
    scope_summary: str = ""

    @classmethod
    def create(
        cls,
        *,
        owner_key: str,
        project_id: str,
        offer_key: str,
        deliverables: tuple[str, ...],
        scope_summary: str = "",
    ) -> "ProjectRequest":
        if not owner_key.strip() or not project_id.strip():
            raise ValueError("An authenticated owner key and project ID are required")
        if offer_key not in OFFER_CATALOG:
            raise ValueError("Unknown catalog offer")
        if not deliverables or any(not item.strip() for item in deliverables):
            raise ValueError("At least one non-empty deliverable is required")
        if any(len(item) > 160 for item in deliverables):
            raise ValueError("Deliverable names must be 160 characters or fewer")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        return cls(
            request_id=str(uuid.uuid4()),
            owner_key=owner_key,
            project_id=project_id,
            offer_key=offer_key,
            catalog_version=CATALOG_VERSION,
            deliverables=tuple(deliverables),
            status="draft",
            created_at=now,
            updated_at=now,
            scope_summary=scope_summary[:2000],
        )

    def transition(self, new_status: RequestStatus) -> "ProjectRequest":
        if new_status not in _ALLOWED_TRANSITIONS[self.status]:
            raise ValueError(f"Invalid request status transition: {self.status} -> {new_status}")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        return replace(self, status=new_status, updated_at=now)
