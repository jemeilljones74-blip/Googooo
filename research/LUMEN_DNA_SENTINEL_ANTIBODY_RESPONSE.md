# LUMEN DNA Sentinel — Antibody Response Engine

## Purpose
The Antibody Response Engine adds a bounded pattern-recognition layer to DNA Sentinel. It compares normalized event features with operator-supplied known signatures and tracks repeated unfamiliar feature patterns within the running process.

## Response logic
1. Normalize and validate each event's identifiers, severity, and bounded feature map.
2. Hash the canonical feature map and compare it with the configured signature set.
3. Recognize exact matches to known signatures.
4. Count unfamiliar fingerprints. A first unfamiliar pattern produces an alert recommendation; recurrence at the configured threshold escalates to manual review.
5. High-severity unfamiliar events are escalated to manual review.
6. If a Sentinel policy engine is supplied, its recommendation may strengthen—but never weaken—the response recommendation.

## Safety and operating boundary
- Signatures are operator-supplied; unknown patterns are never automatically promoted to trusted signatures.
- No downloaded code, scripts, plugins, or executable payloads are accepted.
- No self-modification, code transfer, policy mutation, process termination, host isolation, wallet connection, signing, or transaction action occurs.
- "Quarantine" is a recommendation label only; no system or wallet is actually isolated.
- Unknown-pattern counters are in-memory and reset when the process restarts.
- Feature fingerprints are SHA-256 digests; event identifiers are represented by SHA-256 fingerprints in reports.
- This is a reference analysis component, not a production endpoint security agent.

## Tests
Run:
```bash
python -m unittest tests.test_dna_sentinel_antibody -v
```
The repository's existing DNA Sentinel CI test discovery also includes `test_*sentinel*.py`.
