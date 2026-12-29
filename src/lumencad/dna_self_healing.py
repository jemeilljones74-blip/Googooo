"""DNA Self-Healing Core: detect drift and prepare safe recovery plans.

This module is deliberately non-destructive. It never overwrites production
files or executes repair commands. Recovery requires a trusted baseline,
explicit approval, an external restore executor, and post-restore verification.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from hashlib import sha256
from typing import Iterable


class IntegrityState(str, Enum):
    MATCH = "MATCH"
    DRIFT = "DRIFT"
    MISSING = "MISSING"
    UNTRUSTED_BASELINE = "UNTRUSTED_BASELINE"


@dataclass(frozen=True)
class ArtifactRecord:
    path: str
    sha256: str
    trusted: bool = True


@dataclass(frozen=True)
class DriftRecord:
    path: str
    state: IntegrityState
    expected_sha256: str | None
    observed_sha256: str | None


@dataclass(frozen=True)
class RecoveryPlan:
    status: str
    approval_required: bool
    actions: tuple[dict, ...]
    plan_sha256: str


def digest_bytes(payload: bytes) -> str:
    """Return the SHA-256 digest for exact artifact bytes."""
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")
    return sha256(payload).hexdigest()


def inspect_integrity(
    baseline: Iterable[ArtifactRecord],
    observed: dict[str, bytes],
) -> tuple[DriftRecord, ...]:
    """Compare observed bytes with an independently trusted baseline."""
    records = tuple(baseline)
    if not records:
        raise ValueError("A trusted baseline is required")
    paths = [r.path for r in records]
    if any(not p or p.startswith("/") or ".." in p.split("/") for p in paths):
        raise ValueError("Artifact paths must be safe relative paths")
    if len(paths) != len(set(paths)):
        raise ValueError("Baseline paths must be unique")
    result = []
    for record in records:
        if not record.trusted:
            state, actual = IntegrityState.UNTRUSTED_BASELINE, None
        elif record.path not in observed:
            state, actual = IntegrityState.MISSING, None
        else:
            actual = digest_bytes(observed[record.path])
            state = IntegrityState.MATCH if actual == record.sha256 else IntegrityState.DRIFT
        result.append(DriftRecord(record.path, state, record.sha256, actual))
    return tuple(result)


def prepare_recovery_plan(
    findings: Iterable[DriftRecord],
    *,
    approval_id: str | None = None,
) -> RecoveryPlan:
    """Create a reviewable plan; never perform a restore."""
    rows = tuple(findings)
    if not rows:
        raise ValueError("Integrity findings are required")
    if any(not isinstance(row, DriftRecord) for row in rows):
        raise TypeError("Every finding must be a DriftRecord")
    if len({row.path for row in rows}) != len(rows):
        raise ValueError("Finding paths must be unique")
    unsafe = [r.path for r in rows if r.state is IntegrityState.UNTRUSTED_BASELINE]
    if unsafe:
        actions = tuple({"path": p, "action": "QUARANTINE_AND_REVIEW"} for p in unsafe)
        status = "BLOCKED_UNTRUSTED_BASELINE"
    else:
        actions = tuple(
            {"path": r.path, "action": "RESTORE_FROM_TRUSTED_BASELINE"}
            for r in rows if r.state in (IntegrityState.DRIFT, IntegrityState.MISSING)
        )
        status = "NO_CHANGE_REQUIRED" if not actions else "AWAITING_APPROVAL"
    payload = repr((status, actions, approval_id)).encode("utf-8")
    return RecoveryPlan(
        status=status,
        approval_required=bool(actions),
        actions=actions,
        plan_sha256=sha256(payload).hexdigest(),
    )


def verify_recovery(
    baseline: Iterable[ArtifactRecord],
    restored: dict[str, bytes],
) -> tuple[DriftRecord, ...]:
    """Re-check restored bytes; callers must not infer success from an exit code."""
    return inspect_integrity(baseline, restored)
