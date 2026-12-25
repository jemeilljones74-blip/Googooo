import hashlib
import io
import json
import zipfile

from lumencad.backup import FORMAT, MANIFEST_NAME, inspect_backup
from lumencad.storage import ProjectStore


def _backup():
    payload = b"isolated restore fixture"
    manifest = {
        "format": FORMAT,
        "project": {"id": "source-project", "title": "Source project"},
        "artifacts": [{
            "id": "source-artifact",
            "name": "fixture.txt",
            "content_type": "text/plain",
            "size_bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
        }],
    }
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("fixture.txt", payload)
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
    return stream.getvalue()


def test_backup_restore_imports_to_new_project_without_mutating_original(tmp_path):
    store = ProjectStore(tmp_path / "store")
    issuer, subject = "https://issuer.example", "test-subject"
    original_id = store.create_project(issuer, subject, "Existing project")
    store.add_artifact(issuer, subject, original_id, "keep.txt", b"keep", "text/plain")
    before = store.list_projects(issuer, subject)

    inspected = inspect_backup(_backup())
    restored_id = store.create_project(issuer, subject, "Restored - " + inspected["title"])
    for name, data, content_type in inspected["artifacts"]:
        store.add_artifact(issuer, subject, restored_id, name, data, content_type)

    after = store.list_projects(issuer, subject)
    assert restored_id != original_id
    assert {item["id"] for item in after} >= {item["id"] for item in before}
    assert any(item["id"] == original_id and item["title"] == "Existing project" for item in after)
    restored = store.list_artifacts(issuer, subject, restored_id)
    assert len(restored) == 1 and restored[0]["display_name"] == "fixture.txt"
    metadata, content = store.read_artifact(issuer, subject, restored[0]["id"])
    assert content == b"isolated restore fixture"
    assert hashlib.sha256(content).hexdigest() == metadata["sha256"]
