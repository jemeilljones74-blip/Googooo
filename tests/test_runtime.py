from lumencad.runtime import is_production_environment


def test_production_environment_labels_fail_closed():
    assert is_production_environment("production")
    assert is_production_environment(" PROD ")


def test_development_and_unset_are_not_production():
    assert not is_production_environment("development")
    assert not is_production_environment("test")
    assert not is_production_environment(None)
    assert not is_production_environment("")
