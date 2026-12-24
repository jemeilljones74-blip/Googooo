from __future__ import annotations

import pytest

from lumencad.usage import get_account_usage, record_completed_job


def _record(db, **overrides):
    args = {
        "account_id": "acct-1",
        "project_id": "project-1",
        "job_id": "job-1",
        "idempotency_key": "request-1",
        "usage_type": "premium_compute",
        "units": 3,
        "db_path": db,
    }
    args.update(overrides)
    return record_completed_job(**args)


def test_completed_usage_is_recorded_once_on_retry(tmp_path):
    db = tmp_path / "usage.sqlite3"
    first = _record(db)
    second = _record(db)
    assert first["event_id"] == second["event_id"]
    assert second["status"] == "completed"
    assert len(get_account_usage("acct-1", db_path=db)) == 1


def test_idempotency_key_cannot_be_reused_for_different_payload(tmp_path):
    db = tmp_path / "usage.sqlite3"
    _record(db)
    with pytest.raises(ValueError, match="different usage event"):
        _record(db, units=4)


def test_same_job_cannot_be_recorded_twice_with_new_key(tmp_path):
    db = tmp_path / "usage.sqlite3"
    _record(db)
    with pytest.raises(ValueError, match="already been recorded"):
        _record(db, idempotency_key="request-2")


@pytest.mark.parametrize("units", [0, -1, True, 1.5])
def test_usage_units_must_be_positive_integer(tmp_path, units):
    with pytest.raises(ValueError, match="positive integer"):
        _record(tmp_path / "usage.sqlite3", units=units)


def test_usage_is_scoped_to_account(tmp_path):
    db = tmp_path / "usage.sqlite3"
    _record(db)
    assert get_account_usage("acct-other", db_path=db) == []
