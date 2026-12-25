import pytest

from lumencad.storage import ProjectStore


def test_projects_and_artifacts_persist_between_store_instances(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer-a", "subject-a", "Prototype")
    artifact = store.add_artifact(
        "issuer-a", "subject-a", project, "model.stl", b"solid model", "model/stl"
    )

    reopened = ProjectStore(tmp_path)
    assert [p["id"] for p in reopened.list_projects("issuer-a", "subject-a")] == [project]
    metadata, payload = reopened.read_artifact("issuer-a", "subject-a", artifact)
    assert metadata["display_name"] == "model.stl"
    assert payload == b"solid model"


def test_other_identity_cannot_list_or_read_projects_or_artifacts(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer-a", "subject-a", "Private")
    artifact = store.add_artifact(
        "issuer-a", "subject-a", project, "private.zip", b"secret", "application/zip"
    )
    assert store.list_projects("issuer-b", "subject-b") == []
    with pytest.raises(PermissionError):
        store.list_artifacts("issuer-b", "subject-b", project)
    with pytest.raises(PermissionError):
        store.read_artifact("issuer-b", "subject-b", artifact)
    with pytest.raises(PermissionError):
        store.add_artifact("issuer-b", "subject-b", project, "x.txt", b"x", "text/plain")


@pytest.mark.parametrize("name", ["../secret", "/etc/passwd", "..", "bad\\name", ""])
def test_artifact_name_rejects_path_traversal(tmp_path, name):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer", "subject", "Test")
    with pytest.raises(ValueError):
        store.add_artifact("issuer", "subject", project, name, b"x", "text/plain")


def test_artifact_integrity_is_checked(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer", "subject", "Test")
    artifact = store.add_artifact(
        "issuer", "subject", project, "model.stl", b"correct", "model/stl"
    )
    with store._connect() as db:
        row = db.execute(
            "SELECT storage_name FROM artifacts WHERE id = ?", (artifact,)
        ).fetchone()
    (store.blob_root / row["storage_name"]).write_bytes(b"tampered")
    with pytest.raises(IOError):
        store.read_artifact("issuer", "subject", artifact)


def test_project_revisions_are_immutable_and_linked(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer-a", "subject-a", "Prototype")
    store.add_artifact("issuer-a", "subject-a", project, "first.stl", b"one", "model/stl")
    store.add_artifact("issuer-a", "subject-a", project, "second.stl", b"two", "model/stl")

    revisions = store.list_revisions("issuer-a", "subject-a", project)
    assert len(revisions) == 3
    assert revisions[0]["parent_revision_id"] is None
    assert revisions[0]["manifest"]["artifacts"] == []
    assert revisions[1]["parent_revision_id"] == revisions[0]["id"]
    assert len(revisions[1]["manifest"]["artifacts"]) == 1
    assert revisions[2]["parent_revision_id"] == revisions[1]["id"]
    assert len(revisions[2]["manifest"]["artifacts"]) == 2

    reopened = ProjectStore(tmp_path)
    latest = reopened.read_latest_revision("issuer-a", "subject-a", project)
    assert latest["id"] == revisions[-1]["id"]
    assert latest["manifest_sha256"] == revisions[-1]["manifest_sha256"]


def test_revision_history_is_owner_scoped(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer-a", "subject-a", "Private")
    with pytest.raises(PermissionError):
        store.list_revisions("issuer-b", "subject-b", project)
    with pytest.raises(PermissionError):
        store.read_latest_revision("issuer-b", "subject-b", project)


def test_revision_manifest_tampering_is_detected(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer-a", "subject-a", "Prototype")
    with store._connect() as db:
        db.execute(
            "UPDATE project_revisions SET manifest_json = ? WHERE project_id = ?",
            ('{"changed":true}', project),
        )
    with pytest.raises(IOError, match="revision integrity"):
        store.read_latest_revision("issuer-a", "subject-a", project)
