# LUMEN CAD Product Capability and Release Matrix

**Product owner:** Jemeill Jones  
**Product:** LUMEN CAD  
**Document status:** Development control document  
**Last updated:** 2026-12-24

This matrix separates repository-backed capabilities from planned commercial features. A feature is not considered customer-ready merely because an adapter, mock, design, or test exists.

## Capability states

- **Implemented (local/development):** code exists in the repository; this does not imply hosted availability.
- **Optional integration:** requires separately installed software, model weights, credentials, or hardware.
- **Planned:** product direction only; not represented as available.
- **Release-blocked:** must pass the stated acceptance evidence before external customer use.

## Current product capability

| Capability | Current state | Customer-facing interpretation |
|---|---|---|
| 2D image contour/profile extraction | Implemented (local/development) | A supported raster image can produce visible contour/profile artifacts. |
| SVG and OpenSCAD extrusion export | Implemented (local/development) | Deterministic profile output; extrusion depth is operator supplied. |
| Optional STL export | Optional integration | Requires OpenSCAD installed and available to the runtime. |
| SAM 2 segmentation | Optional integration | Requires separately installed SAM 2 and authorized checkpoint. |
| Depth Anything V2 depth estimation | Optional integration | Relative depth is not automatically metric distance. |
| Stable Fast 3D single-image mesh | Optional integration | Requires separately installed backend and authorized model access. |
| Mesh quality diagnostics | Optional integration | Checks mesh properties; does not prove dimensional accuracy or manufacturability. |
| Mesh geometry measurements | Optional integration | Reports geometric candidates in the mesh's own coordinate units. |
| Faceted STEP export | Optional integration | Requires FreeCAD; mesh-to-faceted-B-rep is not parametric feature recognition. |
| Sonar A-scan / C-scan screening | Implemented (local/development) | Research screening tools only; not a qualified NDT instrument or safety determination. |
| Point-cloud comparison / registration | Implemented (local/development) | Requires compatible coordinate systems, units, control, and project acceptance criteria. |
| Multi-view 3D reconstruction | Product direction / release-blocked | Intended free acquisition feature; do not advertise as generally available until a reproducible workflow, tests, and hosted capacity exist. |
| Verified customer authentication | Partial implementation (development) | Supabase sign-up/sign-in UI, access/refresh-token session handling, refresh, and sign-out are integrated in the app; live provider configuration and production security acceptance remain unverified. |
| Tenant-isolated customer workspace | Partial implementation (development) | Owner-scoped project repository and an RLS migration for profiles, projects, and project events are present; migration application and live cross-tenant denial tests remain release gates. |
| Secure customer file storage | Partial implementation / release-blocked | Private Supabase bucket/policies, owner-checked upload service, randomized object keys, file type/size restrictions, short-lived signed URL logic, app UI, and mocked tests are committed; live provider integration, malware scanning/quarantine, backup/restore, and independent security review remain release gates. |
| Paid downloads / subscriptions | Planned / release-blocked | No live checkout, verified payment webhook, or production entitlement service is established. |
| Independent marketing page | Development draft | Static preview only; not a production customer portal and not evidence of public deployment. |

## Commercial packaging direction

The following is a proposed packaging model, not an active offer or promise of availability.

### Free Explorer
- Product education and sample projects.
- Multi-view reconstruction is intended to remain free once implemented and validated.
- Preview and review of supported outputs.
- No confidential customer uploads until storage, access control, retention, and incident response are approved.

### Project
- Proposed paid project packages and engineering-oriented exports.
- Download entitlement must be checked on the server for every artifact.
- A charge is eligible only after the job is completed and the deliverable is available.
- Failed, cancelled, or duplicate jobs must not create duplicate charges.

### Studio
- Proposed advanced inference, batch processing, project history, and team workflows.
- Requires server-side quotas, auditability, tenant isolation, and support procedures.

### Enterprise
- Proposed organization administration, negotiated service terms, and controlled deployment.
- Requires documented security review, support ownership, backup/restore evidence, and customer-specific acceptance.

No prices, revenue forecasts, or conversion rates are validated in this matrix.

## Mandatory production gates

A feature may move from development to customer-facing production only when its evidence is recorded.

1. **Identity and authorization**
   - Provider token is verified server-side.
   - Provider issuer and subject map to an internal immutable account UUID.
   - Browser-supplied account IDs, roles, and plan labels are never authoritative.
   - Session rotation, expiration, logout, CSRF protection, and privileged-user MFA are tested.
   - Tenant isolation is enforced at the persistence boundary, not only in UI code.

2. **Storage and file handling**
   - Customer objects are private by default and scoped to an account/project.
   - Upload limits, file-signature validation, quarantine, malware scanning, and isolated processing are enabled.
   - Encryption at rest, TLS in transit, key management, backup, and restore are tested.
   - Signed download URLs are short-lived and authorization is rechecked before issuance.
   - Retention, deletion, and incident response are documented.

3. **Payments and entitlements**
   - Hosted checkout is used; the application does not store card numbers or security codes.
   - Webhook signatures are verified against the raw request body.
   - Webhook events are idempotent and reconciled against provider state.
   - Product tier, usage limits, and download entitlements are resolved server-side.
   - No payment is captured for failed, cancelled, or duplicate processing.
   - Refund, dispute, cancellation, and customer-support paths are tested.

4. **Engineering evidence**
   - Every deliverable retains source hash, processing settings, calibration status, software/model versions, and uncertainty notes.
   - Measured, user-calibrated, model-inferred, and unknown geometry remain distinguishable.
   - Multi-view reconstruction is tested on a documented dataset with known scale and ground-truth geometry.
   - Mesh/STEP exports have round-trip checks and documented tolerances.
   - No marketing statement implies manufacturing readiness without qualified validation for the specific use.

5. **Operations**
   - Production hosting, domain, TLS, secrets, monitoring, error reporting, and alert ownership are established.
   - Backup restoration and rollback are rehearsed.
   - Privacy notice, terms, support contact, data retention, and deletion procedures are approved.
   - CI is green on the exact release commit; dependency and license review is complete.

## Release decision record

For each release, record:

- Release tag and commit SHA.
- Environment and deployment URL.
- Test workflow URL and result.
- Security review owner and findings.
- Data/storage/payment provider configuration status (never include secrets).
- Open defects and accepted risks.
- Approved capability list and explicit exclusions.
- Rollback owner and recovery procedure.

A green test suite is necessary but not sufficient for production approval.

## Current public-facing wording

Until the production gates above are satisfied, use language such as:

> LUMEN CAD is in active development. The local development workflow supports image-derived profiles and optional reconstruction/geometry integrations. Hosted customer accounts, confidential-file storage, paid checkout, and production downloads are not yet available.

Do not claim that the product is live, production-secure, payment-enabled, or manufacturing-certified without deployment and acceptance evidence.
