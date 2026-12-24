from dataclasses import replace

import pytest

from lumencad.entitlements import (
    Entitlement, Feature, FeatureLockedError, Plan,
    development_free_entitlement, has_feature, require_feature,
)


def test_free_plan_only_has_basic_profile():
    entitlement = development_free_entitlement()
    assert has_feature(entitlement, Feature.BASIC_PROFILE)
    assert not has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    with pytest.raises(FeatureLockedError):
        require_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)


def test_project_plan_unlocks_exports_and_multiview():
    entitlement = replace(development_free_entitlement(), plan=Plan.PROJECT)
    assert has_feature(entitlement, Feature.SVG_EXPORT)
    assert has_feature(entitlement, Feature.OPENSCAD_EXPORT)
    assert has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    assert not has_feature(entitlement, Feature.TEAM_WORKSPACE)


def test_inactive_subscription_locks_every_feature():
    entitlement = replace(development_free_entitlement(), plan=Plan.STUDIO, active=False)
    assert not has_feature(entitlement, Feature.BASIC_PROFILE)
    assert not has_feature(entitlement, Feature.TEAM_WORKSPACE)


def test_entitlement_rejects_untrusted_source():
    with pytest.raises(ValueError, match="trusted billing adapter"):
        Entitlement("acct-1", Plan.STUDIO, True, "browser_form")


def test_entitlement_requires_account_id():
    with pytest.raises(ValueError, match="account identifier"):
        Entitlement(" ", Plan.FREE, True, "trusted_billing_adapter")
