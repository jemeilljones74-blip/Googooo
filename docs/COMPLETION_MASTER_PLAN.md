# LUMEN software program — completion master plan

**Product owner:** MANSA AURUM LUMEN VENTURES, INC.  
**Program:** LUMEN CAD and engineering workflow platform  
**Document purpose:** Single traceable completion register for implementation, verification, security, and release.

## Completion definition

The program is complete for a stated release only when every in-scope capability has:
1. an implemented user workflow and documented interface;
2. automated tests for normal, boundary, invalid, and failure cases;
3. reproducible evidence from pinned inputs and software versions;
4. human review where interpretation or engineering judgment is required;
5. explicit limits for inferred, measured, calibrated, and unknown data;
6. versioned deliverables and source-to-output provenance;
7. security, privacy, recovery, and operational controls appropriate to its deployment;
8. a release record identifying what passed, what remains restricted, and who approved it.

Passing CI is necessary but not sufficient. A passing test suite does not prove real-world dimensional accuracy, safety, code compliance, or manufacturing readiness.

## Workstream A — CAD and reconstruction
- 2D contour extraction, preview, SVG, OpenSCAD extrusion, and source/output manifest.
- Operator contour editing, loop/hole classification, calibration evidence, and reviewed acceptance.
- COLMAP multi-view reconstruction with camera calibration, coordinate frame, scale, coverage, and uncertainty.
- Mesh diagnostics, feature recognition, parametric CAD, and STEP interoperability.
- Reference datasets, golden outputs, accuracy studies, and repeatability evidence.

**Exit condition:** each output type has a defined accuracy claim, reference test, uncertainty statement, and supported downstream use.

## Workstream B — measured geometry and BUILD-SCAN
- Unified evidence model for photographs, depth, meshes, point clouds, and acoustic scans.
- Traceable metric calibration and coordinate-frame registration.
- Coverage-aware comparisons and project-supplied tolerances.
- Discrepancy register, review states, evidence-linked reports, and reproducible exports.
- Controlled-room demonstrator measured independently.

**Exit condition:** a controlled field study demonstrates declared accuracy against independent reference measurements; unknown/occluded areas remain unknown.

## Workstream C — project lifecycle and deliverables
- Project records, processing jobs, job states, and revision history.
- Persistent versioned packages with hashes and manifest validation.
- Review, approval, acceptance, supersession, export, retention, and deletion events.
- Reproduction of a prior package from the exact source and processing configuration.

**Exit condition:** an operator can reconstruct the full history of a project revision and verify every delivered artifact.

## Workstream D — application security and hosted operations
- Private repository and deployment; secrets managed outside source control.
- Identity provider, MFA/passkeys, server-side authorization, and least privilege.
- Tenant isolation enforced and tested on every data path.
- Private encrypted object/database storage and managed keys.
- Upload malware scanning, quotas, isolated jobs, rate limiting, and abuse monitoring.
- External append-only audit, alerts, encrypted backups, restore drills, incident response.
- Dependency/container/secret scanning and independent security review.

**Exit condition:** security acceptance tests and restore drills pass in the intended hosted environment. Until then, the local SQLite app is development-only and must not receive confidential customer data.

## Workstream E — commercial operations
- Narrow pilot scope, customer consent, data handling, and acceptance criteria.
- Measure delivery cost, review effort, defect rate, turnaround, and willingness to pay.
- Customer support, privacy/retention terms, account lifecycle, billing, and export.
- API and team subscriptions only after stable contracts, tenant isolation, monitoring, and service-level objectives.

**Exit condition:** pilot evidence supports a repeatable offer with known delivery economics and documented operational controls.

## Release sequence

1. **Engineering foundation:** current local application, CLI, geometry modules, provenance, qualification screening, and CI.
2. **Integrated project workflow:** connect project records to jobs, artifacts, revisions, reviews, and audit history.
3. **Validated measurement product:** complete calibration, coordinate-frame, uncertainty, and controlled BUILD-SCAN verification.
4. **Secure hosted product:** implement and independently review identity, authorization, tenant isolation, private storage, audit, and recovery.
5. **Commercial release:** validate pilot delivery, customer acceptance, operating costs, support, and pricing.

## Current verified checkpoint

- Current branch: `security/qualification-evidence-paths`.
- Latest source commit at this checkpoint: `52c6790406edcad46a17f075c1d5ee8790886f7b`.
- The latest code changes add bounded qualification-manifest parsing, duplicate-key rejection, streaming SHA-256 evidence hashing, and size limits for evidence files.
- GitHub Actions runs `51669530000` and `51669524661` for implementation commit `ec5e9ed9`, plus `51669538576` for test commit `52c67904`, were queued/in progress at the time of this checkpoint. Verification is pending; update after completion.
- Earlier latest-head runs `51668865165` and `51668862466` for commit `101d9c26` completed successfully. The upload-hardening runs through `51668816590` also completed successfully.
- Pull request #1 remains open and draft. It is not merged and is not a manufacturing or production release.
- Passing CI verifies only the tests and smoke checks executed by the workflow. It does not validate arbitrary customer geometry, real-world measurement accuracy, hosted security, or manufacturing readiness.

## Non-negotiable evidence rules

- Never label inferred geometry as measured geometry.
- Never report metric dimensions without a defensible calibration source and units.
- Never claim conformance without a customer/project-supplied tolerance and qualified reviewer.
- Never let automated qualification screening authorize manufacturing release.
- Never place confidential customer data, private invention material, credentials, or production audit logs in the public source repository.
- Keep pricing, demand, and revenue assumptions explicitly unvalidated until supported by customer evidence.
