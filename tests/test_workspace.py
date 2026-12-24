import pytest

from lumencad.workspace import (
    create_project,
    get_project,
    list_projects,
    list_project_events,
    update_project,
)


def test_project_lifecycle_and_revision_guard(tmp_path):
    db = tmp_path / "workspace.sqlite3"
    created = create_project("Prototype bracket", "Initial outline conversion", db)
    assert created["status"] == "draft"
    assert created["revision"] == 1
    assert get_project(created["project_id"], db)["project_name"] == "Prototype bracket"

    updated = update_project(
        created["project_id"],
        expected_revision=1,
        status="in_review",
        description="Contour review pending",
        db_path=db,
    )
    assert updated["status"] == "in_review"
    assert updated["revision"] == 2
    with pytest.raises(ValueError, match="changed since it was opened"):
        update_project(created["project_id"], expected_revision=1, status="customer_accepted", db_path=db)
    assert len(list_projects(db)) == 1


def test_project_validation_and_unknown_id(tmp_path):
    db = tmp_path / "workspace.sqlite3"
    with pytest.raises(ValueError):
        create_project("   ", db_path=db)
    with pytest.raises(ValueError):
        create_project("x" * 121, db_path=db)
    assert get_project("not-a-uuid", db) is None
    with pytest.raises(KeyError):
        update_project(
            "00000000-0000-0000-0000-000000000001",
            expected_revision=1,
            status="in_review",
            db_path=db,
        )


def test_project_status_is_restricted(tmp_path):
    db = tmp_path / "workspace.sqlite3"
    item = create_project("Test", db_path=db)
    with pytest.raises(ValueError, match="Unsupported project status"):
        update_project(item["project_id"], expected_revision=1, status="released", db_path=db)



def test_project_event_history_tracks_creation_and_revisions(tmp_path):
    db = tmp_path / "workspace.sqlite3"
    created = create_project("Assembly housing", "Initial intake", db)
    events = list_project_events(created["project_id"], db)
    assert len(events) == 1
    assert events[0]["event_type"] == "created"
    assert events[0]["project_revision"] == 1
    assert events[0]["event_data"]["status"] == "draft"

    update_project(
        created["project_id"],
        expected_revision=1,
        status="in_review",
        description="Engineering review",
        db_path=db,
    )
    events = list_project_events(created["project_id"], db)
    assert [event["project_revision"] for event in events] == [1, 2]
    assert events[1]["event_type"] == "updated"
    assert events[1]["event_data"]["from_status"] == "draft"
    assert events[1]["event_data"]["to_status"] == "in_review"
    assert set(events[1]["event_data"]["changed_fields"]) == {"description", "status"}


def test_invalid_project_id_has_no_event_history(tmp_path):
    assert list_project_events("not-a-uuid", tmp_path / "workspace.sqlite3") == []
