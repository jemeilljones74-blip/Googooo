import pytest

from lumencad.tenant_workspace import (
    create_tenant_project,
    get_tenant_project,
    list_tenant_projects,
    update_tenant_project,
)


def test_tenant_projects_are_isolated(tmp_path):
    db = tmp_path / "tenant.sqlite3"
    a = create_tenant_project("identity-a", "A project", db_path=db)
    b = create_tenant_project("identity-b", "B project", db_path=db)

    assert [p["project_id"] for p in list_tenant_projects("identity-a", db_path=db)] == [a["project_id"]]
    assert [p["project_id"] for p in list_tenant_projects("identity-b", db_path=db)] == [b["project_id"]]
    assert get_tenant_project("identity-b", a["project_id"], db_path=db) is None
    assert get_tenant_project("identity-a", b["project_id"], db_path=db) is None


def test_tenant_cannot_update_another_accounts_project(tmp_path):
    db = tmp_path / "tenant.sqlite3"
    project = create_tenant_project("owner", "Private", db_path=db)
    with pytest.raises(KeyError, match="Project not found"):
        update_tenant_project(
            "other",
            project["project_id"],
            project_name="Stolen",
            description="",
            db_path=db,
        )
    assert get_tenant_project("owner", project["project_id"], db_path=db)["project_name"] == "Private"


def test_account_identifier_is_required(tmp_path):
    with pytest.raises(ValueError, match="verified account"):
        list_tenant_projects(" ", db_path=tmp_path / "tenant.sqlite3")


def test_tenant_project_validation(tmp_path):
    db = tmp_path / "tenant.sqlite3"
    with pytest.raises(ValueError):
        create_tenant_project("acct", " " , db_path=db)
    with pytest.raises(ValueError):
        create_tenant_project("acct", "Valid", "x" * 2001, db_path=db)
