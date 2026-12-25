"""CDM-01 read-only cryptocurrency transaction-intent risk evaluator.

This module never signs, broadcasts, stores keys, or moves funds. Its result is
an advisory gate for a separate wallet confirmation flow.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Iterable

EVM_ADDRESS = re.compile(r"^0x[a-fA-F0-9]{40}$")
TX_KINDS = {"transfer", "token_approval", "contract_call", "bridge"}
MAX_INTENT_AGE_SECONDS = 300


@dataclass(frozen=True)
class TransactionIntent:
    request_id: str
    chain_id: int
    expected_chain_id: int
    account: str
    destination: str
    kind: str
    asset: str
    amount: str
    nonce: int
    created_at: int
    approval_amount: str | None = None
    origin: str | None = None


@dataclass(frozen=True)
class CryptoDecision:
    action: str
    reasons: tuple[str, ...]


def _decimal(value: str, field: str) -> Decimal:
    if not isinstance(value, str) or len(value) > 100:
        raise ValueError(f"invalid {field}")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid {field}") from exc
    if not parsed.is_finite() or parsed < 0:
        raise ValueError(f"invalid {field}")
    return parsed


def _valid_address(value: str) -> bool:
    return isinstance(value, str) and bool(EVM_ADDRESS.fullmatch(value))


def _looks_like_poisoned_address(candidate: str, trusted: Iterable[str]) -> bool:
    """Flag near matches sharing long prefix/suffix; never rewrite the address."""
    candidate = candidate.lower()
    for known in trusted:
        if not _valid_address(known):
            continue
        known = known.lower()
        if candidate != known and (
            candidate[:10] == known[:10] or candidate[-8:] == known[-8:]
        ):
            return True
    return False


def evaluate_intent(
    intent: TransactionIntent,
    *,
    now: int,
    trusted_recipients: Iterable[str] = (),
    known_request_ids: Iterable[str] = (),
    last_nonce: int = -1,
    approval_cap: str = "1000",
) -> CryptoDecision:
    """Return block, human_review, or allow_under_existing_policy."""
    if not isinstance(intent, TransactionIntent):
        raise ValueError("invalid transaction intent")
    for name, value in (("request_id", intent.request_id), ("asset", intent.asset)):
        if not isinstance(value, str) or not value or len(value) > 128:
            raise ValueError(f"invalid {name}")
    if type(intent.chain_id) is not int or type(intent.expected_chain_id) is not int:
        raise ValueError("invalid chain id")
    if type(intent.nonce) is not int or intent.nonce < 0 or type(last_nonce) is not int:
        raise ValueError("invalid nonce")
    if type(intent.created_at) is not int or type(now) is not int or now < 0:
        raise ValueError("invalid timestamp")
    if intent.kind not in TX_KINDS:
        raise ValueError("unsupported transaction kind")
    if not _valid_address(intent.account) or not _valid_address(intent.destination):
        raise ValueError("invalid EVM address")

    amount = _decimal(intent.amount, "amount")
    cap = _decimal(approval_cap, "approval cap")
    if intent.approval_amount is not None:
        approval = _decimal(intent.approval_amount, "approval amount")
    else:
        approval = None

    if intent.created_at > now + 30:
        return CryptoDecision("block", ("future_dated_intent",))
    if now - intent.created_at > MAX_INTENT_AGE_SECONDS:
        return CryptoDecision("block", ("stale_intent",))
    if intent.chain_id != intent.expected_chain_id:
        return CryptoDecision("block", ("chain_id_mismatch",))
    if intent.request_id in set(known_request_ids):
        return CryptoDecision("block", ("duplicate_request_id",))
    if intent.nonce <= last_nonce:
        return CryptoDecision("block", ("replayed_or_stale_nonce",))
    if amount <= 0:
        return CryptoDecision("block", ("non_positive_amount",))

    trusted = tuple(trusted_recipients)
    if _looks_like_poisoned_address(intent.destination, trusted):
        return CryptoDecision("block", ("destination_lookalike_requires_manual_verification",))

    if intent.kind == "token_approval":
        if approval is None:
            return CryptoDecision("human_review", ("approval_amount_missing",))
        if approval == 0:
            return CryptoDecision("human_review", ("approval_revocation_or_zero_allowance_review",))
        if approval > cap:
            return CryptoDecision("human_review", ("approval_exceeds_configured_cap",))
        return CryptoDecision("human_review", ("token_approval_requires_explicit_review",))

    if intent.kind in {"contract_call", "bridge"}:
        return CryptoDecision("human_review", (f"{intent.kind}_requires_explicit_review",))

    if not any(intent.destination.lower() == address.lower() for address in trusted if _valid_address(address)):
        return CryptoDecision("human_review", ("recipient_not_in_trusted_address_book",))

    return CryptoDecision("allow_under_existing_policy", ("baseline_checks_passed_wallet_confirmation_still_required",))
