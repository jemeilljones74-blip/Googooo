"""LUMEN BTC-M1 DNA-inspired defensive security state machine.

This is an offline reference implementation. It does not connect to miners,
wallets, networks, operating-system controls, or production update systems.
The DNA Walker's five reaction stages are preserved as a software state model.
Probabilistic reaction timing is diagnostic only: authorization is deterministic
and requires explicit verification evidence at every replacement gate.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Iterable, Optional
import math
import time

try:
    from tools.dl1_dna_walker_reactions import transition_probability
except ImportError:  # Allows standalone package use outside the original repo.
    def transition_probability(rate_s: float, interval_s: float) -> float:
        if not math.isfinite(rate_s) or not math.isfinite(interval_s):
            raise ValueError("rate and interval must be finite")
        if rate_s < 0 or interval_s < 0:
            raise ValueError("rate and interval must be non-negative")
        return -math.expm1(-rate_s * interval_s)


class WalkerState(str, Enum):
    DETACHED = "detached"
    ATTACHED = "attached"
    FOOTHOLD_RECOGNIZED = "foothold_recognized"
    DISPLACED = "displaced"
    RELEASED = "released"
    QUARANTINED = "quarantined"


REACTION_ORDER = (
    "initial_attachment",
    "foothold_recognition",
    "strand_displacement",
    "release",
    "reattachment",
)


@dataclass(frozen=True)
class VerificationEvidence:
    """Claims supplied by trusted verification adapters; booleans are not proofs."""
    signature_valid: bool
    provenance_valid: bool
    policy_approved: bool
    compatibility_passed: bool
    health_check_passed: bool
    risk_score: float = 0.0


@dataclass(frozen=True)
class CandidateRoute:
    route_id: str
    artifact_version: str
    evidence: VerificationEvidence


@dataclass(frozen=True)
class SecurityEvent:
    event_id: str
    kind: str
    severity: int
    observed_at: float
    detail: str = ""


class DNAInspiredSecurityController:
    """Fail-closed, in-memory model of staged trusted-state replacement.

    State correspondence:
      detached -> attached: monitoring session established
      attached -> recognized: event/foothold classified
      recognized -> displaced: safe candidate staged (old state still active)
      displaced -> released: candidate atomically selected after all gates
      released -> attached: post-switch health verification succeeds

    A failed or ambiguous route enters quarantine. No executable payload is
    downloaded, interpreted, or run. Production integrations must implement
    cryptographic and provenance verifiers outside this simulation.
    """

    def __init__(self, active_version: str, max_risk_score: float = 0.20):
        if not active_version or not isinstance(active_version, str):
            raise ValueError("active_version must be a non-empty string")
        if not math.isfinite(max_risk_score) or not 0 <= max_risk_score <= 1:
            raise ValueError("max_risk_score must be between 0 and 1")
        self.active_version = active_version
        self.previous_version: Optional[str] = None
        self.max_risk_score = max_risk_score
        self.state = WalkerState.DETACHED
        self.staged_route: Optional[CandidateRoute] = None
        self.events: list[dict] = []
        self.last_security_event: Optional[SecurityEvent] = None
        self._record("initialized", {"active_version": active_version})

    def _record(self, reaction: str, data: dict) -> None:
        self.events.append({
            "sequence": len(self.events) + 1,
            "timestamp": time.time(),
            "reaction": reaction,
            "state": self.state.value,
            **data,
        })

    def attach(self) -> None:
        if self.state != WalkerState.DETACHED:
            raise RuntimeError("attach requires detached state")
        self.state = WalkerState.ATTACHED
        self._record("initial_attachment", {"active_version": self.active_version})

    def recognize(self, event: SecurityEvent) -> None:
        if self.state != WalkerState.ATTACHED:
            raise RuntimeError("recognition requires attached state")
        if not event.event_id or not event.kind or not 0 <= event.severity <= 10:
            raise ValueError("event requires id, kind, and severity from 0 to 10")
        self.last_security_event = event
        self.state = WalkerState.FOOTHOLD_RECOGNIZED
        self._record("foothold_recognition", {
            "event_id": event.event_id, "kind": event.kind,
            "severity": event.severity, "detail": event.detail,
        })

    def _route_is_eligible(self, route: CandidateRoute) -> bool:
        e = route.evidence
        return (
            bool(route.route_id and route.artifact_version)
            and e.signature_valid is True
            and e.provenance_valid is True
            and e.policy_approved is True
            and e.compatibility_passed is True
            and e.health_check_passed is True
            and math.isfinite(e.risk_score)
            and 0 <= e.risk_score <= self.max_risk_score
        )

    def select_route(self, routes: Iterable[CandidateRoute]) -> CandidateRoute:
        """Choose one uniquely lowest-risk eligible route; fail closed on ties."""
        eligible = [r for r in routes if self._route_is_eligible(r)]
        if not eligible:
            raise RuntimeError("no route passed all verification gates")
        eligible.sort(key=lambda r: (r.evidence.risk_score, r.route_id))
        best_score = eligible[0].evidence.risk_score
        tied = [r for r in eligible if math.isclose(
            r.evidence.risk_score, best_score, rel_tol=0.0, abs_tol=1e-12
        )]
        if len(tied) != 1:
            raise RuntimeError("ambiguous best route; quarantine required")
        return tied[0]

    def stage(self, routes: Iterable[CandidateRoute]) -> CandidateRoute:
        if self.state != WalkerState.FOOTHOLD_RECOGNIZED:
            raise RuntimeError("staging requires recognized state")
        try:
            chosen = self.select_route(routes)
        except (RuntimeError, ValueError) as exc:
            self.quarantine(str(exc))
            raise
        self.staged_route = chosen
        self.state = WalkerState.DISPLACED
        self._record("strand_displacement", {
            "route_id": chosen.route_id,
            "candidate_version": chosen.artifact_version,
            "risk_score": chosen.evidence.risk_score,
            "active_version_unchanged": self.active_version,
        })
        return chosen

    def release(self) -> None:
        if self.state != WalkerState.DISPLACED or self.staged_route is None:
            raise RuntimeError("release requires a verified staged route")
        if not self._route_is_eligible(self.staged_route):
            self.quarantine("staged route no longer satisfies verification gates")
            raise RuntimeError("staged route failed re-verification")
        self.previous_version = self.active_version
        self.active_version = self.staged_route.artifact_version
        self.state = WalkerState.RELEASED
        self._record("release", {
            "retired_version": self.previous_version,
            "selected_version": self.active_version,
        })

    def reattach(self, post_switch_health_passed: bool) -> None:
        if self.state != WalkerState.RELEASED:
            raise RuntimeError("reattachment requires released state")
        if post_switch_health_passed is not True:
            self.rollback("post-switch health verification failed")
            raise RuntimeError("post-switch health verification failed; rolled back")
        self.state = WalkerState.ATTACHED
        self._record("reattachment", {
            "active_version": self.active_version,
            "rollback_available": self.previous_version is not None,
        })
        self.staged_route = None

    def rollback(self, reason: str) -> None:
        if self.previous_version is not None:
            failed_version = self.active_version
            self.active_version = self.previous_version
            self.previous_version = None
            self._record("rollback", {
                "failed_version": failed_version,
                "restored_version": self.active_version,
                "reason": reason,
            })
        self.staged_route = None
        self.state = WalkerState.QUARANTINED
        self._record("quarantine", {"reason": reason})

    def quarantine(self, reason: str) -> None:
        self.staged_route = None
        self.state = WalkerState.QUARANTINED
        self._record("quarantine", {"reason": reason})

    def snapshot(self) -> dict:
        return {
            "model": "dna_walker_inspired_security_state_machine",
            "state": self.state.value,
            "active_version": self.active_version,
            "previous_version": self.previous_version,
            "staged_route": (
                {"route_id": self.staged_route.route_id,
                 "artifact_version": self.staged_route.artifact_version}
                if self.staged_route else None
            ),
            "event_count": len(self.events),
            "events": list(self.events),
            "limitations": [
                "offline in-memory reference model",
                "verification booleans are test fixtures, not cryptographic proofs",
                "no automatic code mutation or execution",
                "no connection to mining hardware, wallets, pools, or networks",
                "not biologically validated",
            ],
        }


def reaction_readiness(rate_s: float, observation_window_s: float) -> float:
    """Return CTMC reaction probability for analysis; never authorizes a change."""
    return transition_probability(rate_s, observation_window_s)
