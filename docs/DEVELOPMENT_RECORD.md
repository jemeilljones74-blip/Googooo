# LUMEN CAD — Development Record and Engineering Journal

**Product:** LUMEN CAD  
**Product owner / project attribution:** Jemeill Jones  
**Repository:** `jemeilljones74-blip/Googooo`  
**Working branch:** `security/qualification-evidence-paths`  
**Record opened:** 2026-12-24  
**Record type:** Engineering history, implementation evidence, release-state register  
**Status:** Active development; this record is maintained alongside source changes.

## 1. Purpose and recordkeeping rules

This document is the durable engineering record for LUMEN CAD. It captures what has been designed, implemented, tested, and integrated, along with the evidence and limits attached to each claim. It is intended to preserve the project's development history and make future engineering, product, security, and commercial decisions traceable.

The record distinguishes four states:

- **Committed:** source or documentation is present in the repository.
- **Tested:** an automated or manual test has actually run; the exact scope and result must be stated.
- **Deployed:** the change is running in a named hosted environment.
- **Accepted for production:** the relevant operational, security, product, and independent review gates have been satisfied.

These states are not interchangeable. A committed integration is not proof of a live service. A passing CI run is not a production security review. A generated model is not a measured or manufacturing-qualified part.

Project attribution in this record is to Jemeill Jones. Supporting software tools are not represented as project owners or inventors.

## 2. Product direction and customer value

LUMEN CAD is being developed as an image-to-geometry and engineering evidence workspace. The product direction is to let customers explore and review useful geometry workflows at no cost, then pay for exportable deliverables and higher-value professional capabilities.

### Commercial product principles recorded

1. **Free access:** project exploration, basic profile processing and on-screen review, with multi-view 3D reconstruction intended to remain free.
2. **Project upgrade:** proposed paid access to downloadable SVG, OpenSCAD, provenance manifests, and complete CAD/reconstruction packages.
3. **Studio upgrade:** proposed premium single-image 3D inference, team workflows, priority processing, and advanced reports.
4. **Usage-based services:** only after authenticated identity, server-side job metering, transparent prices/units, idempotent billing, and reconciliation are deployed.
5. **Fair billing:** do not charge for failed, cancelled, or duplicate jobs. Keep multi-view reconstruction free; do not silently meter it.

The packaging is a product strategy, not an active subscription offer. Prices, demand, conversion, and unit economics remain unvalidated. Checkout and paid entitlements are not live.

## 3. Engineering capability history

The repository has accumulated the following functional research and engineering paths. Each remains subject to its stated calibration and validation boundaries.

### Image-to-profile workflow
- Raster image intake and visible contour extraction.
- SVG profile and OpenSCAD extrusion generation.
- Optional STL output when OpenSCAD is installed.
- Source SHA-256, processing settings, calibration metadata, and artifact manifests.
- Operator review of contours over the source image.

### Optional vision and 3D integrations
- Segment Anything 2 adapter path, requiring a separately installed environment and authorized model checkpoint.
- Depth Anything V2 depth-estimation adapter; relative model depth must not be represented as metric distance without independent calibration.
- Stable Fast 3D single-image mesh adapter; requires its own runtime, authorized weights/access, and license review.
- Open3D mesh diagnostics and geometry measurement integrations.
- FreeCAD-based faceted STEP export; this is mesh-to-faceted-B-rep conversion, not parametric feature recognition.

### Measurement, scan, and geometry research
- Sonar A-scan pulse-echo screening with explicit sample rate and material velocity.
- Coordinate-tagged multi-position sonar C-scan candidate mapping and point-cloud export.
- Survey-control rigid registration using explicit corresponding points.
- Registered point-cloud comparison with deviation statistics.
- Multi-cloud concatenation only after inputs declare a common coordinate frame and units.
- Evidence-based manufacturing qualification dossier screening.

These capabilities do not independently certify dimensional accuracy, structural safety, material suitability, NDT compliance, or manufacturing readiness. Metric claims require traceable calibration and uncertainty evidence. Human and qualified engineering review remain separate acceptance steps.

## 4. Project lifecycle and data controls

### Existing local project workflow
The application includes a local project registry and constrained project status/revision workflow. Project events and artifact provenance are designed to make changes reviewable. Local SQLite remains a development component and is not the production customer data system.

### Supabase account and project foundation
The application code includes Supabase account creation and password sign-in, access/refresh-token session handling, session refresh, and sign-out. The project repository layer scopes project queries to the authenticated owner. The tenant-foundation SQL migration defines:
- `profiles`, `projects`, and `project_events`;
- row-level security for profile and project ownership;
- owner-scoped project event reads/inserts;
- automatic project-created/project-updated history rows;
- a private `lumen-cad-private` Storage bucket (100 MiB object limit);
- Storage object policies scoped to the authenticated user's first path segment.

**Deployment boundary:** the migration is a repository artifact. It has not been applied to a live Supabase project in this development record. No live account, tenant-isolation acceptance test, or hosted production environment is claimed.

### Private project object-storage code
The current branch adds `src/lumencad/private_storage.py` and a project-workspace UI:
- verifies the project exists for the current authenticated owner before upload;
- constructs object keys from the verified owner, project ID, and a random UUID filename;
- allows a constrained set of project file extensions and corresponding content types;
- enforces a 100 MiB application-level size limit;
- stores objects in the private `lumen-cad-private` bucket;
- issues signed download URLs with a 30–600 second lifetime;
- rejects object keys outside the current owner's project namespace;
- exposes upload and temporary-download actions in the selected project workspace.

Automated mocked tests cover random owner-scoped keys, rejection of a project not owned by the user, rejection of another user's object key, and signed-URL lifetime bounds.

**Important limitation:** these tests are mocked contract tests, not live Supabase integration tests. They do not prove that the migration has been applied, that provider policies are configured in a real project, or that uploads/downloads succeed in a hosted environment. Malware scanning, quarantine, isolated processing, managed key operations, backup/restore, and independent security review remain production gates.

## 5. Security and privacy decisions

- The GitHub repository is public at the time of this record. Do not commit credentials, tokens, confidential customer files, private inventory, private CAD source, or proprietary reference imagery.
- Keep private customer assets in a separately administered private storage service, not Git.
- Authentication and tenant authorization must be enforced server-side; browser-supplied user IDs or plan names are not authoritative.
- Customer objects must remain private by default. Signed download links must be short-lived.
- File validation and size limits are supporting controls, not a substitute for malware scanning and sandboxed processing.
- A local HMAC-linked audit chain is not an independently administered immutable/WORM audit system.
- Production approval requires dependency/container/secret scanning, alerting, incident response, retention/deletion procedures, encrypted backups, restore drills, and independent review.

## 6. Commit and verification ledger

### Previously recorded implementation commits

The following commit identifiers and scopes were recorded in the development history available when this journal was opened:

| Commit | Recorded scope |
|---|---|
| `a4fe3df` | Security policy and release gates |
| `0af08ab` | Private inventory/generated-file exclusions |
| `381542b` | Streamlit authentication and project integration |
| `c6e1a69` | Project repository layer |
| `438fe37` | Automatic project history |
| `fecf13f` | Supabase dependency integration |
| `290d046` | Session refresh and sign-out |
| `d97cfac` | Documentation update |
| `82f3c7e` | Workflow/branch configuration and exception-handling updates |

### Private storage implementation increment — 2026-12-24

| Commit | Change |
|---|---|
| `49d9080` | Added private project storage service |
| `c46d485` | Added private storage unit/contract tests |
| `6f5b149` | Integrated private upload and temporary-download actions into the app |
| `c8f7760` | Updated application documentation and integration notes |

Working branch head observed while preparing this record: `c8f776089e31c3dc0783cb1f767ca1c873d8433d`.

### CI evidence snapshot

- GitHub Actions runs `51667327538` and `51667330429` for commit `82f3c7e99114bf04ce9f2caf36cad460a0035617` were observed completed successfully.
- At the time this journal was prepared, the newest runs associated with commits `49d9080`, `c46d485`, `6f5b149`, and `c8f7760` were still reported as `in_progress`.
- Therefore, no passing CI result is claimed here for the private-storage increment. Update this ledger after those exact runs complete.

## 7. Current product/release state

| Area | Evidence-backed state | Not yet established |
|---|---|---|
| Local image/profile workflow | Implemented in repository | Broad accuracy qualification |
| Optional 3D/vision/geometry integrations | Adapters and modules exist | All model runtimes hosted and licensed; metric accuracy |
| Multi-view reconstruction | COLMAP workflow is implemented in the repository and app path | General hosted availability, reference-dataset accuracy, metric scale validation |
| Free multi-view positioning | Recorded product rule | Production plan enforcement |
| Supabase authentication UI/session flow | Code integrated | Live provider configuration and production session/security acceptance |
| Tenant project repository and RLS migration | Code and SQL migration present | Migration applied and cross-tenant tests passed against live provider |
| Private file storage | Service/UI code, SQL bucket/policies, mocked tests | Live Supabase integration and production file-safety controls |
| Paid exports/subscriptions | Product packaging and server-side entitlement design | Payment provider, verified webhooks, entitlement service, billing reconciliation |
| Hosted deployment | Container deployment instructions exist | Named production deployment, monitoring, secrets, backups, restore evidence |
| Manufacturing qualification | Evidence-dossier screening workflow exists | Independent engineering approval and physical validation |

## 8. Immediate engineering follow-through

The next source-backed development work should continue in the same branch and extend this record as implementation changes land:

1. Run and record the exact CI outcomes for the private-storage commits; repair failures before treating the increment as verified.
2. Add live-provider integration tests in a dedicated non-production Supabase project, including cross-account denial for project reads, object reads, uploads, and signed URL issuance.
3. Confirm Storage policies and application checks agree on account/project ownership; test direct API access paths, not only the Streamlit UI.
4. Add malware scanning/quarantine and isolated processing before accepting untrusted customer files.
5. Add project-linked processing jobs, immutable artifact versions, hashes, and server-side usage records.
6. Implement paid exports only after provider-backed identity, job completion, billing webhook verification, idempotency, refunds, and server-side entitlement checks.
7. Keep the Free multi-view promise intact while paid downloads and Studio capabilities are validated.
8. Update this journal on every material code, test, deployment, or release decision.

## 9. Change-entry template

Append a new entry for each material increment:

- **Date:**
- **Branch / commit:**
- **Problem or objective:**
- **Implementation:**
- **Files changed:**
- **Tests executed and exact result:**
- **Security/privacy impact:**
- **Product/commercial impact:**
- **Known limitations:**
- **Deployment state:**
- **Next linked engineering decision:**

---

**Recordkeeping rule:** preserve the evidence, not just the success story. Every future entry must say what changed, what was actually verified, and what remains unproven.


## 10. Security hardening increment — 2026-12-24

**Commits:** `907f15b` and `f9d88bd`  
**Follow-on tests:** `d0c9de2`

The private upload service was hardened beyond extension and client-declared MIME checks:

- PNG, JPEG, WebP, and ZIP uploads now require expected leading file signatures.
- JSON uploads must parse as UTF-8 JSON.
- Text-based CAD uploads must decode as UTF-8 and reject NUL bytes.
- SVG uploads reject script/foreign-object/doctype/entity constructs, event-handler attributes, and common external-resource references.
- STL uploads reject implausibly short binary payloads unless they begin as ASCII STL; full mesh validation remains downstream.
- Project identifiers are parsed as UUIDs and canonical formatting is enforced before querying the project table.
- Added tests for image extension/signature mismatch, active SVG rejection, and malformed project UUID rejection.

**Security boundary:** these checks reduce obvious spoofing and active-content risk; they are not malware detection, archive-bomb protection, parser sandboxing, or full file-format validation. Files must be quarantined and scanned before automated processing in a production environment.

### Latest CI snapshot

The documentation-only commits `840092b`, `29f635c`, and `24a80b5` have successful workflow runs recorded as `51668378034`, `51668382447`, and `51668386923` respectively. The application/private-storage run for `c8f7760` completed successfully as `51668069548`.

For the security-hardening changes, runs `51668765513` and `51668756932` were still in progress at the time of this entry; follow-up runs `51668779059` and `51668773635` were queued for commit `f9d88bd`. Do not mark the hardening increment verified until the latest relevant runs complete successfully.


## 11. Interim proprietary-work protection — 2026-12-24

**Commits:** `ada6b12` and `0414170`

- Added `docs/PROPRIETARY_WORK_PROTECTION.md`, establishing an interim proprietary-handling policy while formal ownership paperwork remains pending.
- Added `.github/CODEOWNERS` requesting the project owner account as reviewer for all paths.
- Linked the protection policy from the README.
- Recorded the critical limitation: the repository is public; notices, CODEOWNERS, and ignore rules do not make it private or erase prior commit history.
- Documented release gates for branch protection, access control, secret handling, third-party license review, customer-data isolation, and incident response.

**Enforcement status:** CODEOWNERS is present, but review enforcement requires repository rules/branch protection to be enabled by an authorized administrator. Repository visibility has not been changed by this commit. Treat all public repository content as publicly viewable until an administrator confirms private visibility.


## 12. Qualification dossier resource-safety hardening — 2026-12-24

**Commits:** `ec5e9ed9` (implementation) and `52c67904` (tests)

- Qualification manifests are now limited to 1 MiB before parsing.
- Duplicate JSON object keys are rejected to prevent ambiguous evidence declarations.
- Evidence files are size-checked before hashing; the screening limit is 250 MiB per evidence file.
- SHA-256 calculation now streams in 1 MiB chunks rather than loading an entire evidence file into memory.
- Added regression tests for duplicate manifest keys, oversized manifests, and oversized evidence files.
- The dossier's existing path-containment checks remain in place; evidence outside the dossier is rejected.
- These controls improve parser and resource-exhaustion resilience. They do not replace malware scanning, isolated parsing, authenticated evidence custody, or independent engineering review.

**Verification:** GitHub Actions runs `51669530000` and `51669524661` for implementation commit `ec5e9ed9` and run `51669538576` for test commit `52c67904` were queued/in progress when this entry was written. Do not mark this increment verified until the latest head's workflow completes successfully.


## 13. Supabase migration correctness and regression coverage — 2026-12-24

**Commits:** `ea1eb18ccfe5f9b9f2e5cbecbe6c8d11a828e22c` (SQL fix) and `ddafc7b261c9ff411be2785dc47509bafc8f02a6` (contract tests)

- Corrected the PostgreSQL trigger function delimiter in `supabase/migrations/202612240001_tenant_foundation.sql` from an invalid single-dollar delimiter to valid `$$` quoting.
- Added static migration-contract tests covering valid trigger quoting, row-level security on tenant tables, owner-scoped private Storage policies, and the absence of client update/delete policies for project-event history.
- This is source-level validation only. It does not apply the migration to a live Supabase project or replace a live two-account isolation test.

**CI:** Workflow runs `51670016802` and `51670010059` for the SQL fix were queued when this record was written. The regression-test commit is the current branch head; its run must complete successfully before this increment is marked verified.

**Deployment boundary:** Repository visibility is still public, branch protection is disabled, the pull request remains draft, and the Supabase project has not been configured or migrated. No customer onboarding or paid billing is enabled.


### Audit-history write boundary correction

**Commits:** `9b459306a5037671250a924189f6d831dd31e968` and `81dd3fa7fe4a93e4a7957597a7f2b45dc3b015db`

- Removed the authenticated-client INSERT policy on `project_events`. Owners can read their own project history, but cannot manufacture audit rows directly through the client API.
- The database trigger remains the intended event writer for project creation and updates.
- Updated the migration-contract test to fail if a client INSERT policy is reintroduced.
- This does not make the event table independently immutable against database administrators or privileged service-role access; production audit retention still needs a separately administered append-only destination.


## 13. Operational deployment runbook — 2026-12-24

**Commit:** `fd9281580834fda9a3658bb7b3d3a07425720044`

Added `docs/OPERATIONS_RUNBOOK.md` covering:
- Reproducible local build, test, container startup, and health-check procedure.
- Dedicated Supabase project setup and controlled application of the tenant migration.
- Required two-account cross-tenant authorization tests.
- Container-host requirements, HTTPS, health checks, resource limits, and secret-manager configuration.
- Explicit billing hold until signed webhook verification, replay/idempotency controls, subscription reconciliation, and server-side paid entitlement checks are implemented.
- Pilot acceptance tests, evidence capture, rollback, and release authorization records.

**Operational boundary:** This runbook documents the operator procedure; it does not execute or attest to a live Supabase migration, hosting deployment, payment-provider integration, security review, or backup restoration. Repository visibility remains public and branch protection remains disabled at this checkpoint. Paid checkout and paid downloads remain unavailable. Free multi-view reconstruction and on-screen review remain the intended entry experience.


## 14. CI failure root-cause correction — 2026-12-24

**Commit:** `24757fcd951801aa8a6a34a2e861f76a5bec0c71`

Inspection of the failing unit-test workflow identified a malformed PostgreSQL dollar-quote terminator in `record_project_event()`: the function ended with `$;` instead of the matching `$$;`. Corrected the migration. The existing migration contract test explicitly checks the matching delimiter. This is a source correction only; the latest commit has not yet passed CI and the migration has not been applied to a live Supabase project.


## 15. Tenant migration delimiter corrected — 2026-12-24

**Commit:** `ff4de0e33d1e0235cd88e6f0903e3f41e1fbee6b`

- Corrected the actual `record_project_event()` PL/pgSQL function terminator from `$;` to the matching `$$;`.
- Re-read the committed migration from GitHub and verified the corrected delimiter is present.
- GitHub Actions run `51672263755` was queued for this commit at the time of recording. CI verification remains pending.
- This source correction does not mean the migration has been applied to a live Supabase project or that production tenant isolation has been validated.


## 16. Migration contract CI assertion aligned to actual SQL — 2026-12-24

**Commit:** `0dc612a0cc762e19acaed5100bec96498a54f4cd`

- Retrieved the failed GitHub Actions job log for commit `809bdca0e16d005dd7a421d0edc655677c877e52`.
- Confirmed 126 tests passed and one migration-contract test failed because its expected string omitted the actual `on public.projects;` clause from the valid DROP TRIGGER statement.
- Inspected the committed migration and confirmed the function is closed by `$$;` and the following trigger statement is syntactically complete.
- Corrected the regression test to assert the exact complete SQL statement instead of the truncated expectation.
- A fresh workflow was triggered by this test-only correction. Its result must be checked before treating CI as green.


## 17. PostgreSQL delimiter assertion repaired — 2026-12-24

**Commit:** `7c9a9ee24176c5f227302069a795825613e1052a`

- Re-read the failing CI log and the exact committed migration and test source.
- Confirmed the migration function correctly closes with the PostgreSQL dollar-quote delimiter `$$;`.
- Found the regression test itself expected the malformed single-dollar terminator `$;`, causing the CI failure despite the migration being correct.
- Corrected the test to assert the exact `$$;` terminator and complete following DROP TRIGGER statement.
- The next CI run must pass before this change is considered verified. No live Supabase migration or production tenant-isolation test has been performed.


## 18. Commercial billing verification foundation — 2026-12-24

**Commits:**
- `df1bccf856ab3fd7b07fb4b13bd9029f72300a49` — add `src/lumencad/billing.py`.
- `b31652ce5ba20bbf6f07ff04332dd795a75183fa` — add `tests/test_billing.py`.

Implemented a standard-library Stripe webhook verification foundation:
- Verifies timestamped HMAC-SHA256 signatures using constant-time comparison.
- Enforces a bounded timestamp tolerance and a 1 MB payload limit.
- Rejects missing secrets, malformed signatures, invalid JSON, and unsupported event types.
- Extracts provider event/customer/object identifiers and configured Price IDs only after signature verification.
- Resolves paid plans only from server-side configured Stripe Price IDs; unknown IDs do not grant a plan.

**Explicit limitation:** this is signature verification and event parsing, not a complete billing integration. Durable event-id idempotency, subscription-state persistence, Stripe customer/account binding, checkout creation, cancellation/refund handling, reconciliation, and live provider acceptance tests remain unimplemented. No paid entitlements are granted by this module. Keep checkout disabled until those controls are complete.

GitHub Actions runs `51675764223`, `51675769275`, and `51675771275` were queued for these commits when this record was written; their final results must be checked separately.


## 18. Commercial subscription activation path implemented in source — 2026-12-24

**Implementation commits:** `1247e0c`, `88d4c1d`, `e0f893d`, `32657b8`, `0c52c4f`, `e5f870f`, `b099d64`, `dfa002a`, `e417879`, `b47b0aa`, `25041b3`, `3a53c3a`, `64ee81a`.

- Added private per-user subscription state with RLS and a service-role-only RPC to apply subscription events idempotently.
- Added authenticated Stripe Checkout Edge Function for Project and Studio plans using server-side configured Price IDs and authenticated Supabase identity.
- Added Stripe webhook Edge Function with timestamp tolerance and HMAC signature verification; paid plan is derived from server-side Price ID configuration, not browser claims.
- Configured checkout to require JWT and webhook to bypass Supabase JWT only because it validates Stripe's signature itself.
- Connected the Streamlit app to read the signed-in account's server-written subscription row; missing, inactive, or unavailable billing state resolves to Free.
- Added tests for active, trialing, past-due, missing, and unavailable subscription state.
- Added secret-name documentation only; no credentials or real Price IDs were added to the repository.

**Verification boundary:** GitHub Actions for the current implementation commits are queued/in progress; no green result for the final head is claimed. The Supabase migration and Edge Functions have not been deployed to a live project. Stripe test-mode checkout and webhook delivery have not been executed. Production payments, customer billing management, refund reconciliation, and invoice-failure reconciliation remain disabled/unverified. The repository is still public and the pull request remains draft. Do not accept customer payments or confidential customer data until live integration and security acceptance tests pass.
