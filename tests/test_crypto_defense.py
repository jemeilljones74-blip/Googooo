import pytest

from lumencad.crypto_defense import TransactionIntent, evaluate_intent

ACCOUNT = "0x1111111111111111111111111111111111111111"
TRUSTED = "0x2222222222222222222222222222222222222222"


def intent(**overrides):
    values = dict(
        request_id="req-001",
        chain_id=1,
        expected_chain_id=1,
        account=ACCOUNT,
        destination=TRUSTED,
        kind="transfer",
        asset="ETH",
        amount="0.25",
        nonce=8,
        created_at=990,
    )
    values.update(overrides)
    return TransactionIntent(**values)


def test_known_recipient_transfer_passes_baseline_gate():
    result = evaluate_intent(intent(), now=1000, trusted_recipients=[TRUSTED], last_nonce=7)
    assert result.action == "allow_under_existing_policy"


def test_wrong_chain_is_blocked():
    result = evaluate_intent(intent(chain_id=5), now=1000, trusted_recipients=[TRUSTED])
    assert result.action == "block"
    assert "chain_id_mismatch" in result.reasons


def test_unknown_recipient_requires_review():
    other = "0x3333333333333333333333333333333333333333"
    result = evaluate_intent(intent(destination=other), now=1000, trusted_recipients=[TRUSTED])
    assert result.action == "human_review"


def test_lookalike_destination_is_blocked_without_rewriting():
    lookalike = "0x2222222222999999999999999999999999999999"
    result = evaluate_intent(intent(destination=lookalike), now=1000, trusted_recipients=[TRUSTED])
    assert result.action == "block"
    assert "destination_lookalike_requires_manual_verification" in result.reasons


def test_duplicate_request_id_blocked():
    result = evaluate_intent(intent(), now=1000, trusted_recipients=[TRUSTED],
                             known_request_ids=["req-001"])
    assert result.action == "block"


def test_old_nonce_blocked():
    result = evaluate_intent(intent(nonce=7), now=1000, trusted_recipients=[TRUSTED], last_nonce=7)
    assert result.action == "block"


def test_stale_intent_blocked():
    result = evaluate_intent(intent(created_at=600), now=1000, trusted_recipients=[TRUSTED])
    assert result.action == "block"


def test_unlimited_approval_requires_review():
    result = evaluate_intent(intent(kind="token_approval", approval_amount="999999999999"),
                             now=1000, trusted_recipients=[TRUSTED])
    assert result.action == "human_review"


def test_contract_call_never_auto_allowed():
    result = evaluate_intent(intent(kind="contract_call"), now=1000,
                             trusted_recipients=[TRUSTED])
    assert result.action == "human_review"


def test_invalid_amount_rejected():
    with pytest.raises(ValueError):
        evaluate_intent(intent(amount="-1"), now=1000, trusted_recipients=[TRUSTED])


def test_invalid_address_rejected():
    with pytest.raises(ValueError):
        evaluate_intent(intent(destination="not-an-address"), now=1000)


def test_non_positive_amount_blocked():
    result = evaluate_intent(intent(amount="0"), now=1000, trusted_recipients=[TRUSTED])
    assert result.action == "block"
