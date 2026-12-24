"""Server-side feature entitlements for LUMEN CAD.

Plans are resolved by trusted application infrastructure. Never accept a plan
name, subscription status, or payment claim from a browser form or query string.
Until an authenticated billing adapter is installed, callers must use FREE.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Plan(str, Enum):
    FREE = "free"
    PROJECT = "project"
    STUDIO = "studio"


class Feature(str, Enum):
    BASIC_PROFILE = "basic_profile"
    SVG_EXPORT = "svg_export"
    OPENSCAD_EXPORT = "openscad_export"
    MULTIVIEW_RECONSTRUCTION = "multiview_reconstruction"
    MULTIVIEW_EXPORT = "multiview_export"
    SINGLE_IMAGE_3D = "single_image_3d"
    TEAM_WORKSPACE = "team_workspace"
    PRIORITY_PROCESSING = "priority_processing"
    ADVANCED_REPORTS = "advanced_reports"


PLAN_FEATURES = {
    Plan.FREE: frozenset({Feature.BASIC_PROFILE, Feature.MULTIVIEW_RECONSTRUCTION}),
    Plan.PROJECT: frozenset({
        Feature.BASIC_PROFILE, Feature.MULTIVIEW_RECONSTRUCTION,
        Feature.SVG_EXPORT, Feature.OPENSCAD_EXPORT, Feature.MULTIVIEW_EXPORT,
    }),
    Plan.STUDIO: frozenset(Feature),
}


@dataclass(frozen=True)
class Entitlement:
    account_id: str
    plan: Plan
    active: bool
    source: str

    def __post_init__(self) -> None:
        if not self.account_id.strip():
            raise ValueError("Entitlement requires an authenticated account identifier.")
        if self.source != "trusted_billing_adapter":
            raise ValueError("Entitlements must originate from the trusted billing adapter.")


class FeatureLockedError(PermissionError):
    """Raised when the account does not have an active entitlement."""


def has_feature(entitlement: Entitlement, feature: Feature) -> bool:
    return entitlement.active and feature in PLAN_FEATURES[entitlement.plan]


def require_feature(entitlement: Entitlement, feature: Feature) -> None:
    if not has_feature(entitlement, feature):
        raise FeatureLockedError(
            f"Feature {feature.value!r} requires an active paid plan. Choose an eligible plan to unlock it."
        )


def locked_features(entitlement: Entitlement) -> frozenset[Feature]:
    if not entitlement.active:
        return frozenset(Feature)
    return frozenset(Feature) - PLAN_FEATURES[entitlement.plan]


def plan_summary() -> dict[Plan, frozenset[Feature]]:
    """Return immutable server-defined plan capabilities for product UI."""
    return {plan: features for plan, features in PLAN_FEATURES.items()}


def development_free_entitlement() -> Entitlement:
    """Safe default until authentication and billing are connected."""
    return Entitlement(
        account_id="local-development",
        plan=Plan.FREE,
        active=True,
        source="trusted_billing_adapter",
    )
