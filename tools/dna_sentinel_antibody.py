"""LUMEN DNA Sentinel antibody response: bounded, data-only threat pattern analysis.

This engine compares normalized telemetry features with operator-supplied
signatures, counts recurring unknown patterns, and emits recommendations.
It does not learn trusted signatures automatically, execute code, isolate
systems, alter policies, or enforce responses.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from typing import Any, Mapping

_KIND = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")
_SIGNATURE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
MAX_FEATURES = 32
MAX_EVENTS = 5_000
MAX_TRACKED_PATTERNS = 10_000


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def _fingerprint(features: Mapping[str, Any]) -> str:
    return hashlib.sha256(_canonical(features)).hexdigest()


def _normalize_features(value: Any) -> dict:
    if not isinstance(value, Mapping) or not 1 <= len(value) <= MAX_FEATURES:
        raise ValueError("features must be an object with 1 to 32 entries")
    normalized = {}
    for key, item in value.items():
        if not isinstance(key, str) or not _KIND.fullmatch(key):
            raise ValueError("feature names must be normalized identifiers")
        if isinstance(item, bool):
            normalized[key] = item
        elif isinstance(item, int):
            if not -(2**63) <= item < 2**63:
                raise ValueError("integer feature is out of range")
            normalized[key] = item
        elif isinstance(item, str) and len(item) <= 256:
            normalized[key] = item
        else:
            raise ValueError("feature values must be bounded strings, integers, or booleans")
    return dict(sorted(normalized.items()))


class AntibodyResponseEngine:
    """Compare event features to known signatures and flag recurring novelty."""

    def __init__(self, known_signatures: Mapping[str, Mapping[str, Any]] | None = None,
                 recurrence_threshold: int = 2, policy_engine: Any = None):
        if isinstance(recurrence_threshold, bool) or not isinstance(recurrence_threshold, int) or not 2 <= recurrence_threshold <= 100:
            raise ValueError("recurrence_threshold must be an integer from 2 to 100")
        self._threshold = recurrence_threshold
        self._policy_engine = policy_engine
        self._signatures = {}
        for signature_id, features in (known_signatures or {}).items():
            if not isinstance(signature_id, str) or not _SIGNATURE_ID.fullmatch(signature_id):
                raise ValueError("invalid signature identifier")
            if signature_id in self._signatures:
                raise ValueError("duplicate signature identifier")
            normalized = _normalize_features(features)
            self._signatures[_fingerprint(normalized)] = signature_id
        self._unknown_counts = Counter()

    def analyze(self, events: list[Mapping[str, Any]]) -> dict:
        if not isinstance(events, list) or len(events) > MAX_EVENTS:
            raise ValueError("events must be a list containing at most 5000 entries")
        results = []
        for event in events:
            if not isinstance(event, Mapping):
                raise ValueError("each event must be an object")
            event_id = event.get("event_id")
            kind = event.get("signal_kind")
            severity = event.get("severity")
            if not isinstance(event_id, str) or not event_id or len(event_id) > 256:
                raise ValueError("event_id must be a non-empty string up to 256 characters")
            if not isinstance(kind, str) or not _KIND.fullmatch(kind):
                raise ValueError("invalid signal_kind")
            if isinstance(severity, bool) or not isinstance(severity, int) or not 0 <= severity <= 10:
                raise ValueError("severity must be an integer from 0 to 10")
            features = _normalize_features(event.get("features"))
            fingerprint = _fingerprint(features)
            signature_id = self._signatures.get(fingerprint)

            if signature_id is not None:
                classification = "known_threat_pattern"
                recurrence = None
                recommendation = "quarantine" if severity >= 8 else "manual_review"
                reason = "event features match an operator-supplied signature"
            else:
                if fingerprint not in self._unknown_counts and len(self._unknown_counts) >= MAX_TRACKED_PATTERNS:
                    raise ValueError("unknown pattern tracking limit reached")
                self._unknown_counts[fingerprint] += 1
                recurrence = self._unknown_counts[fingerprint]
                classification = "recurring_unrecognized_pattern" if recurrence >= self._threshold else "unrecognized_pattern"
                recommendation = "manual_review" if recurrence >= self._threshold or severity >= 8 else "alert"
                reason = ("unrecognized feature pattern has recurred" if recurrence >= self._threshold
                          else "feature pattern is not in the trusted signature set")

            policy_result = None
            if self._policy_engine is not None:
                policy_result = self._policy_engine.evaluate(kind, severity)
                if policy_result.get("enforcement") != "recommendation_only":
                    raise ValueError("policy engine returned an unsupported enforcement mode")
                # Policy may strengthen a recommendation, never weaken a known/recurring finding.
                ranks = {"alert": 1, "manual_review": 2, "quarantine": 3}
                if ranks.get(policy_result.get("decision"), 0) > ranks[recommendation]:
                    recommendation = policy_result["decision"]

            results.append({
                "event_fingerprint": hashlib.sha256(event_id.encode("utf-8")).hexdigest(),
                "feature_fingerprint": fingerprint,
                "classification": classification,
                "matched_signature": signature_id,
                "recurrence_count": recurrence,
                "recommended_action": recommendation,
                "reason": reason,
                "policy_recommendation": policy_result,
            })

        return {
            "schema": "lumen-dna-sentinel-antibody-report/v1",
            "events_analyzed": len(results),
            "known_signature_count": len(self._signatures),
            "results": results,
            "response_mode": "recommendation_only",
            "enforcement": "none",
            "automatic_signature_learning": False,
            "code_execution": False,
            "system_isolation_performed": False,
        }
