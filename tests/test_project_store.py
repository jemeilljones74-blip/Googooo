from types import SimpleNamespace

import pytest

from lumencad.project_store import ProjectStoreError, UserProjectStore


class Query:
    def __init__(self, rows=None):
        self.rows = rows or []
        self.filters = []
        self.operation = None
        self.payload = None

    def select(self, fields):
        self.operation = "select"
        return self

    def eq(self, key, value):
        self.filters.append((key, value))
        return self

    def order(self, key, desc=False):
        return self

    def insert(self, payload):
        self.operation, self.payload = "insert", payload
        return self

    def update(self, payload):
        self.operation, self.payload = "update", payload
        return self

    def execute(self):
        return SimpleNamespace(data=self.rows)


class FakeClient:
    def __init__(self, rows=None):
        self.query = Query(rows)
        self.postgrest = SimpleNamespace(auth=lambda token: setattr(self, "token", token))

    def table(self, name):
        assert name == "projects"
        return self.query


def identity_verifier(token, **kwargs):
    assert token == "verified-token"
    return SimpleNamespace(subject="verified-user-id")


def test_create_uses_verified_subject_not_caller_owner(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "public-key")
    client = FakeClient([{"id": "p1", "owner_id": "verified-user-id"}])
    store = UserProjectStore.from_access_token(
        "verified-token",
        client_factory=lambda *_: client,
        identity_verifier=identity_verifier,
    )
    created = store.create_project("Prototype", "Test")
    assert created["id"] == "p1"
    assert client.query.payload["owner_id"] == "verified-user-id"
    assert client.token == "verified-token"


def test_list_always_filters_to_verified_owner():
    client = FakeClient([])
    store = UserProjectStore(client, SimpleNamespace(subject="verified-user-id"))
    assert store.list_projects() == []
    assert ("owner_id", "verified-user-id") in client.query.filters


def test_update_uses_owner_and_expected_revision():
    client = FakeClient([{"id": "p1", "revision": 3}])
    store = UserProjectStore(client, SimpleNamespace(subject="verified-user-id"))
    updated = store.update_project("p1", expected_revision=2, name="Updated")
    assert updated["revision"] == 3
    assert ("owner_id", "verified-user-id") in client.query.filters
    assert ("revision", 2) in client.query.filters
    assert client.query.payload["revision"] == 3


def test_stale_or_foreign_project_fails_closed():
    client = FakeClient([])
    store = UserProjectStore(client, SimpleNamespace(subject="verified-user-id"))
    with pytest.raises(ProjectStoreError):
        store.update_project("p1", expected_revision=2, name="Updated")


@pytest.mark.parametrize("name", ["", " " , "x" * 121])
def test_invalid_project_name_rejected_before_database(name):
    client = FakeClient([])
    store = UserProjectStore(client, SimpleNamespace(subject="verified-user-id"))
    with pytest.raises(ValueError):
        store.create_project(name)
