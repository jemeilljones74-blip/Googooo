# CDM-01 — Cryptocurrency Defensive Security Specification

**Program:** DNA Security / LUMEN CAD
**Design owner:** Jemeill Llamar Jones
**Branch:** security/lumencad-defense-in-depth
**Status:** Initial defensive specification; integration and validation pending

## 1. Mission

Add a defensive security layer for cryptocurrency applications and wallet transaction workflows. CDM-01 evaluates transaction intent and security telemetry before a user authorizes a transaction. It is not a wallet, custodian, exchange, trading system, or blockchain exploit tool.

## 2. Threat coverage

| Threat | Defensive control |
|---|---|
| Wrong network or chain | Compare requested chain ID with the user's configured expected chain; block mismatch |
| Address substitution or clipboard poisoning | Compare destination against a locally maintained trusted-recipient book; flag unfamiliar destinations for human review |
| Address poisoning lookalikes | Compare destination prefix/suffix against recent trusted addresses and flag near matches; never auto-correct a destination |
| Duplicate or replayed request | Deduplicate request IDs and enforce monotonic nonce state per account and chain |
| Stale transaction request | Enforce a short configurable intent age |
| Unexpected token approval | Flag approvals above a configured cap; flag unlimited approvals for explicit review |
| Opaque contract call | Require explicit human review; do not infer safety from a selector or contract label alone |
| Compromised RPC response | Require independent RPC/provider corroboration for high-risk read-only signals; show source disagreement |
| Malicious wallet-connect prompt | Bind the displayed origin, requested chain, account, and requested permissions to the approval record |
| Phishing and fake support | Detect known indicators from curated threat feeds; do not ask users to disclose seed phrases or private keys |
| Bridge and cross-chain risk | Treat bridge operations as high-risk; verify destination chain, bridge identity, asset, amount, and independent status signals |
| Key compromise | Keep keys outside CDM-01; rely on wallet/hardware signer controls and revocation/recovery procedures |

## 3. Transaction intent contract

The first implementation accepts a normalized, read-only intent:
- unique request ID;
- chain ID and configured expected chain ID;
- account address;
- destination address;
- transaction kind: transfer, token approval, or contract call;
- asset symbol;
- amount as a decimal string;
- optional token approval amount;
- account nonce;
- creation timestamp;
- wallet origin / dapp origin where available.

The module returns a decision: `block`, `human_review`, or `allow_under_existing_policy`, with explicit reason codes. This decision is advisory policy evaluation. It does not authorize a wallet signature by itself.

## 4. Safety and trust boundaries

- Never request, store, log, transmit, or display seed phrases, private keys, recovery phrases, or raw signer secrets.
- Never sign, broadcast, swap, bridge, stake, lend, or transfer assets.
- Never auto-approve a contract call or token allowance.
- Never silently rewrite a destination address.
- Never treat a token name, ticker, website, verified badge, or explorer label as proof of legitimacy.
- Treat unknown contract calls and bridge operations as human-review cases.
- Do not make a “safe contract” guarantee from static checks.
- Use read-only RPC access for monitoring; compare independent sources when possible.
- Protect policy updates with the DNA Security signed-bundle and approval pipeline.
- Maintain a local emergency pause and a clear audit trail without recording secrets.

## 5. Decision rules

1. Malformed fields, unsupported transaction kinds, invalid EVM addresses, invalid decimal values, or invalid timestamps are rejected.
2. Chain mismatch is blocked.
3. Reused request ID, stale nonce, or duplicate transaction fingerprint is blocked.
4. An unfamiliar recipient requires human review.
5. A destination that resembles a known trusted recipient but is not identical is blocked for manual verification; the system never substitutes the address.
6. Token approvals above the configured cap or unlimited approvals require human review.
7. Contract calls and bridge operations require human review.
8. A low-risk transfer can only be returned as `allow_under_existing_policy` when chain, recipient, amount, nonce, freshness, and deduplication checks pass. The wallet must still present its own confirmation and signing controls.

## 6. Architecture integration

CDM-01 feeds normalized security observations into DAE-03. Its policy decisions are delivered through DAE-02 signed policy bundles. It does not gain signing authority from either module.

Future components:
- CDM-02 wallet-origin and permission monitor;
- CDM-03 token-approval inventory and revocation guidance;
- CDM-04 read-only chain anomaly monitor;
- CDM-05 smart-contract and bridge risk signal aggregator;
- CDM-06 incident response and account recovery playbooks.

## 7. Validation plan

Use synthetic transaction intents and local test chains only. Test wrong-chain blocking, address mismatch, lookalike detection, stale and repeated nonces, duplicate request IDs, approval caps, malformed amounts, unknown contract calls, and safe handling of secret-like fields. Confirm that no test path signs or broadcasts a transaction.

## 8. Status

This specification defines the defensive scope. The first local policy evaluator is a prototype only. No live wallet integration, private-key handling, transaction signing, blockchain monitoring service, or production protection is claimed.
