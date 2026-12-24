# LUMEN CAD roadmap

This roadmap records implementation status separately from validation and release approval. A checked implementation item means code exists; it does not imply field accuracy, independent review, or production readiness.

## Milestone 0.1 — image outline to editable profile
- [x] Raster image ingestion through OpenCV
- [x] Visible edge and contour extraction
- [x] SVG profile output
- [x] OpenSCAD linear-extrusion output
- [x] Optional one-length pixel calibration input
- [x] Source hash and assumptions manifest
- [x] Contour review preview overlaid on source image
- [ ] Golden-image regression suite across representative real-world image classes
- [ ] Independent dimensional verification against traceable reference parts

## Milestone 0.2 — operator review and robust contours
- [x] Preview image with detected contours overlaid
- [ ] Foreground/background selection and threshold controls with saved review settings
- [ ] Select, remove, and join contours in the application
- [ ] Explicit outer-loop/hole classification review
- [ ] Unit and scale confirmation with independent verification evidence
- [ ] Human review record linked to an immutable package revision

## Milestone 0.3 — multi-view reconstruction
- [x] Multi-image project intake with upload count and byte limits
- [x] Camera feature matching and sparse/dense reconstruction through COLMAP adapter
- [x] Point-cloud output and optional dense meshing
- [x] Reconstruction provenance and explicit arbitrary-scale limitation
- [ ] Camera calibration evidence and metric scale solution integrated into project coordinate frames
- [ ] Confidence, coverage, and occlusion visualization
- [ ] Independent known-object accuracy study across capture conditions
- [ ] Repeatability tests on pinned reference datasets

## Milestone 0.4 — editable CAD conversion
- [x] Mesh topology/bounds diagnostics
- [x] Geometry measurements and candidate planar-region analysis
- [x] Faceted STEP export adapter through FreeCAD
- [ ] Feature primitives, editable sketches, and parametric constraints
- [ ] Cross-section and profile editing
- [ ] Source-to-feature provenance map
- [ ] STEP round-trip and target-CAD compatibility test matrix
- [ ] Parametric feature recognition validated against annotated reference parts

## Milestone 0.5 — measured geometry and BUILD-SCAN
- [x] Point-cloud registration from explicit corresponding control points
- [x] Registered point-cloud comparison and deviation statistics
- [x] Multi-cloud concatenation with declared common units and coordinate frame
- [x] Sonar A-scan screening and coordinate-tagged C-scan candidate mapping
- [ ] Unified measurement/evidence schema across image, depth, mesh, point cloud, and sonar
- [ ] Metric calibration and uncertainty propagation
- [ ] Coverage-aware surface comparison with fail-closed handling of poor overlap
- [ ] Controlled-room demonstrator against independent survey measurements
- [ ] Qualified reviewer workflow and signed review record

## Milestone 0.6 — project lifecycle and deliverable control
- [x] Local SQLite project metadata registry
- [x] Constrained project workflow statuses and optimistic revision guard
- [x] Source/output SHA-256 and size records in conversion manifest
- [x] Downloadable package includes original source and generated outputs
- [ ] Project-linked processing jobs and status history
- [ ] Persistent, versioned deliverable storage with integrity verification
- [ ] Review, approval, customer acceptance, and supersession events
- [ ] Exportable project audit history and reproducibility record
- [ ] Retention and deletion workflow with tested behavior

## Milestone 0.7 — secure hosted product
- [ ] Private source repository and private deployment configuration
- [ ] Maintained identity provider with MFA/passkeys
- [ ] Server-side role-based authorization on every project and artifact operation
- [ ] Tenant isolation tests and cross-tenant denial tests
- [ ] Private encrypted database/object storage with managed key rotation
- [ ] Malware scanning, upload quotas, isolated processing, and rate limits
- [ ] External append-only/WORM audit retention
- [ ] Encrypted backups and successful restore drills
- [ ] Dependency, container, and secret scanning; monitoring and alerting
- [ ] Incident response, privacy/retention terms, and operational support procedures
- [ ] Independent application security review

## Milestone 0.8 — commercial release
- [ ] Representative customer pilot using non-confidential or contractually approved data
- [ ] Documented acceptance criteria, review effort, delivery time, and support process
- [ ] Validated willingness to pay and delivery economics
- [ ] Versioned API contracts, quotas, monitoring, and service-level objectives before API launch
- [ ] Billing, subscription lifecycle, customer export, and account closure workflows
- [ ] Release checklist, operator runbook, backup/restore evidence, and rollback plan

## Verification gates

1. Unit tests for input validation, geometry calculations, serialization, state transitions, and failure paths.
2. Golden-image and synthetic-geometry tests with declared fixtures and expected numeric results.
3. OpenSCAD and FreeCAD integration tests where those tools are installed.
4. Independent visual review of generated profiles, meshes, and reports.
5. Dimensional verification against traceable references before claiming metric accuracy.
6. Coordinate-frame, calibration, and uncertainty evidence before comparing measured geometry.
7. Fail-closed behavior for missing scale, invalid units, poor registration, missing evidence, or incomplete review.
8. Reproducibility tests with pinned software/model versions and input hashes.
9. Security tests for authorization, tenant isolation, upload handling, storage, audit, and recovery.
10. Manufacturing review remains separate from successful file generation or automated evidence screening.

## Current engineering boundary

The application contains multiple functional research and engineering modules, but they are not one fully integrated, validated, secure hosted product. A single image cannot uniquely determine hidden geometry or absolute scale. Multi-view reconstruction requires adequate overlap and calibration; inferred geometry must remain distinguishable from measured geometry. Mesh and STEP exports do not establish parametric design intent or manufacturing suitability. Manufacturing release requires qualified independent authority review.

The current local SQLite workspace is metadata-only. The repository is public. Do not use this deployment for confidential customer files or proprietary invention records. Hosted customer onboarding remains blocked until the security milestone is implemented and independently verified.

## Build intelligence reference

The BUILD-SCAN construction workflow is specified in:
- `docs/BUILD_INTELLIGENCE_SPEC.md`
- `docs/BUILD_SCAN_DATA_CONTRACT.json`
- `docs/BUILD_SCAN_VERIFICATION_MATRIX.md`

First demonstrator: one controlled room or building section. Required sequence: source capture and provenance → metric calibration → coordinate registration → measured geometry → reference comparison → deviation report and human review. No autonomous code compliance, structural adequacy, hidden-services detection, or approval of construction work is in scope for the first demonstrator.
