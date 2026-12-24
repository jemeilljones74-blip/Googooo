from dataclasses import replace

import pytest

from lumencad.entitlements import (
    Entitlement, Feature, FeatureLockedError, Plan,
    development_free_entitlement, has_feature, require_feature,
)


def test_free_plan_includes_basic_profile_and_multi_view_reconstruction():
    entitlement = development_free_entitlement()
    assert has_feature(entitlement, Feature.BASIC_PROFILE)
    assert has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    require_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    assert not has_feature(entitlement, Feature.MULTIVIEW_EXPORT)
    assert not has_feature(entitlement, Feature.SINGLE_IMAGE_3D)
    with pytest.raises(FeatureLockedError):
        require_feature(entitlement, Feature.SINGLE_IMAGE_3D)


def test_project_plan_unlocks_downloadable_deliverables_only():
    entitlement = replace(development_free_entitlement(), plan=Plan.PROJECT)
    assert has_feature(entitlement, Feature.SVG_EXPORT)
    assert has_feature(entitlement, Feature.OPENSCAD_EXPORT)
    assert has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    assert has_feature(entitlement, Feature.MULTIVIEW_EXPORT)
    assert not has_feature(entitlement, Feature.SINGLE_IMAGE_3D)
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



def test_studio_unlocks_compute_intensive_3d_features():
    entitlement = replace(development_free_entitlement(), plan=Plan.STUDIO)
    assert has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    assert has_feature(entitlement, Feature.SINGLE_IMAGE_3D)
    assert has_feature(entitlement, Feature.ADVANCED_REPORTS)


def test_free_plan_can_reconstruct_but_cannot_download_reconstruction_package():
    entitlement = development_free_entitlement()
    require_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
    with pytest.raises(FeatureLockedError):
        require_feature(entitlement, Feature.MULTIVIEW_EXPORT)
