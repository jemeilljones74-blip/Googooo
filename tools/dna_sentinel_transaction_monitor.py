"""Read-only transaction telemetry analyzer for LUMEN DNA Sentinel.

Accepts already-exported, normalized transaction metadata. It never connects to
wallets or chains, handles no seed/private-key material, signs nothing, and
cannot submit, cancel, or alter transactions.
"""
from __future__ import annotations

import hashlib
import json
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Mapping

SUPPORTED_CHAINS = frozenset({"bitcoin", "ethereum", "solana", "polygon", "base"})
REQUIRED = frozenset({"event_id", "chain", "direction", "amount", "asset", "timestamp"})
MAX_RECORDS = 10_000


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _amount(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise ValueError("amount must be a decimal-compatible scalar")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("amount must be numeric") from exc
    if not result.is_finite() or result < 0:
        raise ValueError("amount must be finite and non-negative")
    return result


class ReadOnlyTransactionMonitor:
    """Analyze normalized exports and return explainable, non-enforcing findings."""

    def __init__(self, max_outgoing_by_asset: Mapping[str, str | int | float] | None = None,
                 approved_destination_hashes: Iterable[str] = ()):
        self._limits = {str(k).upper(): _amount(v) for k, v in (max_outgoing_by_asset or {}).items()}
        self._approved = frozenset(approved_destination_hashes)
        if any(len(x) != 64 or any(c not in "0123456789abcdef" for c in x) for x in self._approved):
            raise ValueError("approved destinations must be lowercase SHA-256 fingerprints")

    def analyze(self, records: Iterable[Mapping[str, Any]]) -> dict:
        if isinstance(records, (str, bytes, Mapping)):
            raise ValueError("records must be an iterable of transaction objects")
        findings = []
        seen = set()
        count = 0
        for record in records:
            count += 1
            if count > MAX_RECORDS:
                raise ValueError("record limit exceeded")
            if not isinstance(record, Mapping) or not REQUIRED.issubset(record):
                raise ValueError("transaction record is missing required fields")
            event_id = record["event_id"]
            if not isinstance(event_id, str) or not event_id or len(event_id) > 256:
                raise ValueError("event_id must be a non-empty string up to 256 characters")
            event_fp = _digest(event_id)
            if event_fp in seen:
                findings.append(self._finding("duplicate_event_id", "high", event_fp,
                                               "Repeated event identifier in supplied export"))
            seen.add(event_fp)

            chain = record["chain"]
            if not isinstance(chain, str) or chain.lower() not in SUPPORTED_CHAINS:
                findings.append(self._finding("unsupported_chain", "medium", event_fp,
                                               "Chain is not in the monitor's supported metadata set"))
            direction = record["direction"]
            if direction not in {"in", "out"}:
                raise ValueError("direction must be 'in' or 'out'")
            amount = _amount(record["amount"])
            asset = record["asset"]
            if not isinstance(asset, str) or not asset or len(asset) > 24:
                raise ValueError("asset must be a short non-empty symbol")
            timestamp = record["timestamp"]
            if not isinstance(timestamp, str) or len(timestamp) > 64 or "T" not in timestamp:
                raise ValueError("timestamp must be an ISO-8601 datetime string")

            if direction == "out" and asset.upper() in self._limits and amount > self._limits[asset.upper()]:
                findings.append(self._finding("outgoing_amount_over_limit", "high", event_fp,
                                               "Outgoing amount exceeds the configured review threshold"))
            destination = record.get("destination")
            if direction == "out" and self._approved and destination is not None:
                if not isinstance(destination, str) or len(destination) > 256:
                    raise ValueError("destination must be a bounded identifier")
                if _digest(destination) not in self._approved:
                    findings.append(self._finding("unrecognized_destination", "medium", event_fp,
                                                   "Outgoing destination is not in the approved fingerprint set"))

        return {
            "schema": "lumen-dna-sentinel-transaction-report/v1",
            "records_analyzed": count,
            "finding_count": len(findings),
            "findings": findings,
            "mode": "read_only",
            "enforcement": "none",
            "sensitive_material_accessed": False,
        }

    @staticmethod
    def _finding(code: str, severity: str, event_fingerprint: str, explanation: str) -> dict:
        return {
            "code": code,
            "severity": severity,
            "event_fingerprint": event_fingerprint,
            "explanation": explanation,
            "recommended_action": "manual_review",
        }
