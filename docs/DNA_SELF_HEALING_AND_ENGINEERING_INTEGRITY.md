# DNA Self-Healing Core and Engineering Integrity Gate

## Self-Healing Core

The core compares observed artifact bytes with a trusted baseline, detects
modified or missing files, and creates a deterministic, reviewable recovery
plan. It is intentionally non-destructive: it does not execute shell commands,
overwrite production files, or restore from an untrusted baseline.

Recovery lifecycle:
1. Establish a baseline through a separately controlled trusted signing process.
2. Inspect current artifacts and record drift.
3. Quarantine suspicious artifacts using the deployment platform's controls.
4. Generate a recovery plan and require an authorized approval.
5. Restore only from the trusted baseline using a separately authorized executor.
6. Verify exact restored bytes against the baseline.
7. Run tests, security checks, health probes, and DNA Launch Guardian again.

SHA-256 detects byte changes but does not establish who created a baseline.
Production trust requires authenticated signatures, protected signing keys,
and restricted baseline publication.

## Engineering Integrity Gate

Image-derived geometry must not be released for manufacturing solely because
contours were extracted. The gate requires independently verified scale,
measured extrusion depth, independent metrology, geometry validation,
source provenance, and valid contours. Missing evidence blocks manufacturing
release. Research and prototype exports remain distinct from manufacturing approval.

## Current LUMEN CAD uploaded report

The supplied report says calibration is uncalibrated, no independent scale is
verified, extrusion depth is user-selected rather than measured, and output is
not a manufacturing-release model. Those conditions correctly produce a
research/prototype-only decision.

## Scope

These modules provide decision logic and tests. They do not yet wire an
automated production quarantine/restore executor or the app's release UI.
