from types import SimpleNamespace

import pytest

from lumencad.private_storage import PrivateProjectStorage
from lumencad.project_store import ProjectStoreError


class FakeBucket:
    def __init__(self):
        self.uploaded = None

    def upload(self, key, data, file_options):
        self.uploaded = (key, data, file_options)

    def create_signed_url(self, key, ttl):
        return {"signedUrl": f"https://storage.invalid/{key}?ttl={ttl}"}


class FakeStorage:
    def __init__(self):
        self.bucket = FakeBucket()

    def from_(self, name):
        assert name == "lumen-cad-private"
        return self.bucket


class FakeQuery:
    def __init__(self, rows):
        self.rows = rows
        self.filters = []

    def select(self, fields):
        return self

    def eq(self, field, value):
        self.filters.append((field, value))
        return self

    def execute(self):
        return SimpleNamespace(data=self.rows)


class FakeClient:
    def __init__(self, rows):
        self.query = FakeQuery(rows)
        self.storage = FakeStorage()

    def table(self, name):
        assert name == "projects"
        return self.query


def test_upload_builds_key_from_verified_owner_and_random_name():
    client = FakeClient([{"id": "11111111-1111-1111-1111-111111111111"}])
    store = SimpleNamespace(client=client, owner_id="verified-user")
    result = PrivateProjectStorage(store).upload(
        "11111111-1111-1111-1111-111111111111", "model.stl", b"solid test",
        "application/octet-stream",
    )
    assert result.object_key.startswith("verified-user/projects/")
    assert result.object_key.endswith(".stl")
    assert "model.stl" not in result.object_key


def test_upload_rejects_project_not_owned_by_user():
    client = FakeClient([])
    store = SimpleNamespace(client=client, owner_id="verified-user")
    with pytest.raises(ProjectStoreError):
        PrivateProjectStorage(store).upload(
            "11111111-1111-1111-1111-111111111111", "model.stl", b"solid test",
            "application/octet-stream",
        )


def test_signed_url_refuses_foreign_object():
    client = FakeClient([])
    store = SimpleNamespace(client=client, owner_id="verified-user")
    with pytest.raises(ProjectStoreError):
        PrivateProjectStorage(store).create_download_url(
            "another-user/projects/abc/model.stl"
        )


def test_signed_url_is_short_lived():
    client = FakeClient([])
    store = SimpleNamespace(client=client, owner_id="verified-user")
    url = PrivateProjectStorage(store).create_download_url(
        "verified-user/projects/abc/model.stl", 60
    )
    assert "ttl=60" in url
