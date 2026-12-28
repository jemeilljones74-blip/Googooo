# LUMEN DNA Sentinel — Signed Adaptive Policy Engine

## Purpose
This increment adds a bounded policy-update layer to the offline DNA Sentinel
reference model. It addresses adaptive defense without permitting untrusted code
to rewrite itself during an incident.

## Implemented
- Ed25519 verification of policy updates against an explicit trusted public-key
  map. Private signing keys remain outside the application.
- Canonical JSON signatures and SHA-256 policy digests.
- Exact one-step policy version advancement and parent-digest lineage checks.
- Time-window checks, duplicate-rule rejection, strict field validation, and
  allowlisted actions only: alert, manual_review, quarantine.
- Deterministic signal evaluation. Unknown signal kinds default to manual_review.
- Policy history records policy digests in memory.

## Deliberate boundaries
- Decisions are recommendations only; this module does not isolate a host,
  terminate processes, change wallet settings, sign transactions, or move funds.
- Updates contain policy data only; no scripts, plugins, executable payloads,
  dynamic imports, or self-modifying code are accepted.
- No autonomous learning or automatic policy authoring is claimed. A future
  learning layer may prepare candidate policy changes from confirmed events,
  but a trusted signer must approve and sign them before activation.
- The trust map and active policy are in-memory in this reference implementation.
  Production persistence, KMS-backed key rotation, authorization, rollback
  protection, independent review, and integration tests remain future work.

## Validation
Run:
`python -m unittest tests.test_btc_m1_dna_security tests.test_dna_sentinel_policy -v`
