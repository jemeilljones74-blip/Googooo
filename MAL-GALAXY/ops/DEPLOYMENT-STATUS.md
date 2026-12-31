# MAL GALAXY Deployment Status

## Identity and architecture
- Owner: Jemeill Llamar Jones.
- Enterprise: MANSA AURUM LUMEN VENTURES, INC.
- Independent from LUMEN; separate source directory and release branch.
- Hybrid strategy: MAL-owned control plane and software; dedicated/cloud compute initially; owned physical servers can join as capacity expands.

## Implemented in repository
- Structured security audit ledger records privileged application creation/deletion and deployment queue/cancellation operations; records include actor label, action, resource, metadata, timestamp and SHA-256 event digest. Regression tests added. This is not immutable storage; external independently permissioned audit anchoring remains outstanding.
- Server-generated `X-Request-ID` values are returned on HTTP responses and bound into privileged security-audit metadata, enabling request-to-event correlation without recording authorization headers or request bodies. Regression test committed and CI-verified in run #86.
- Admin and worker credentials are explicitly tested as non-interchangeable: admin credentials are rejected by internal worker endpoints, and worker credentials are rejected by administrative API endpoints. The regression test is committed and passed in GitHub Actions run #86.
- FastAPI control-plane API and browser dashboard.
- Application registry and deployment queue/history.
- Authenticated worker claim/result contract, OCI digest validation, event history, cancellation and worker cancellation polling.
- Worker claim now includes registered application build metadata (repository, branch, runtime, requested commit) and explicit immutable-image/DNA requirements.
- Secure isolated build-worker contract documented, including rootless ephemeral execution, resource/network limits, short-lived credentials, independent signing service, scan gates and cancellation cleanup.
- SQLAlchemy persistence with SQLite development default and PostgreSQL support.
- Docker image definition.
- Local Docker Compose stack for API + PostgreSQL, persistent database volume, health checks and loopback-only API port.
- Shared admin-token authentication gate on platform/app/deployment API routes; dashboard stores the token in sessionStorage for the browser session.
- Admin token and worker token supplied separately through environment variables; example env file and runbook updated.
- Environment template and secret-excluding .gitignore.
- API tests and GitHub Actions CI workflow, including PostgreSQL-backed tests, shell syntax validation, Docker Compose configuration validation, and a private API + PostgreSQL container-stack smoke test with an HTTP health check.
- Production service-auth hardening: admin and worker credentials must be at least 32 characters and distinct when production mode is enabled; constant-time comparisons retained; regression tests added and CI-verified in run #86.
- MAL GALAXY DNA browser security baseline: CSP, anti-framing/content-type/referrer/permissions headers, no-store API responses, and production-mode API documentation disabling; regression tests added and CI-verified in run #86.
- Independent MAL GALAXY DNA release-provenance library: canonical release manifests, SHA-256 artifact-set digests, Ed25519 signing/verification, and tests for tampering, untrusted keys and invalid artifacts.
- Deployment admission now requires a valid trusted Ed25519 manifest; it binds application identity, registered repository, requested commit (when supplied), runtime and the exact immutable image digest. Verified signed manifests are persisted in a dedicated release-attestation table with manifest hash and key ID.
- CI compile step includes the new DNA module and tests; pytest discovers both control-plane and DNA test suites.
- Local operations and hybrid production runbook.
- Ubuntu 24.04 cloud-init baseline for a first MAL-controlled Linux host: key-only SSH, UFW deny-inbound baseline, Fail2ban and unattended security updates.
- Single-node bootstrap script: generates unique random PostgreSQL/admin/worker secrets with restrictive file permissions and starts the existing private Docker Compose control-plane + PostgreSQL stack.
- Infrastructure bring-up guide documents cloud VM and owned-hardware paths, minimum development sizing, private-only network boundary and release gates.

## Additional worker-lease implementation

- Worker queue reliability improvement (implemented and CI-verified in GitHub Actions run #86): deployments now receive a 120-second lease with a one-time random claim token; only the matching token can heartbeat or report a result; the stored token is SHA-256 hashed; heartbeats renew the lease; expired or legacy lease-less building jobs can be reclaimed; each claim increments an attempt counter; lease metadata is cleared after terminal build results.
- Added idempotent startup migration for existing deployment tables to add lease metadata columns. PostgreSQL is the required production queue database; SQLite is for development/tests and does not provide equivalent concurrent SKIP LOCKED worker semantics.
- Added regression tests for heartbeat, missing lease-token rejection, expired-lease reclaim, and stale-worker token rejection. These tests passed in run #86 (25 passed, 1 warning).

## Verification status
- GitHub Actions run #86 completed successfully for the latest worker-lease commit queried on this branch. The `control-plane` job passed dependency installation, Python compilation, and the complete pytest suite: **25 passed, 1 deprecation warning, 0 failures**.
- The passing run #86 suite used SQLite and includes worker lease/heartbeat/reclaim and DNA provenance regression tests. Run #88 was associated with the pre-PostgreSQL workflow revision, so its PostgreSQL-only concurrency test was skipped. The corrected PostgreSQL 16-backed workflow is now executing as run #90; its result is pending. Neither CI run proves a production deployment.
- Docker Compose deployment has not been executed in this environment; no local runtime verification is claimed. CI now executes a real Compose build/start/health-check/teardown workflow; that new step is committed but its run result has not yet been verified. The new bootstrap script and cloud-init configuration are repository assets, not evidence of a running server.

## Not yet operational
- No MAL GALAXY production host/cluster has been provisioned. The new cloud-init and bootstrap assets are committed, but have not been executed against a real host.
- No isolated BuildKit executor or OCI registry is connected; the worker contract is specified but no code-executing worker is deployed.
- No live application scheduler/runtime, ingress, custom domains or TLS automation.
- Admin and worker APIs still use shared service tokens rather than end-user identity, MFA, organization RBAC or tenant isolation. Production mode now rejects weak or reused service tokens. Browser security headers are a baseline only; no WAF, rate limiting, KMS, centralized security monitoring or incident-response system is connected.
- GALAXY DNA cybersecurity is not yet a complete production security system. The current implemented protections cover release provenance and baseline browser response headers only.
- GALAXY DNA is now enforced at worker-result/deployment admission and signed manifests are persisted for audit. It is not yet wired to a real isolated builder or private OCI registry, and no production signing keys are provisioned.
- No managed database provisioning, object storage, persistent application volumes, tested backup/restore, metrics/logging pipeline or metering.
- The worker API is a queue contract, not a source-code builder. Keep the control plane private until authentication and security gates pass.
- Therefore this is an expanding development foundation, not yet a live Railway-equivalent service.

## Next engineering sequence
1. Confirm the latest CI run, including PostgreSQL concurrency and the new Docker Compose end-to-end smoke test; fix any failures before provisioning production capacity.
2. Implement user/org identity, RBAC and tenant isolation.
3. Implement isolated BuildKit worker with per-job resource/network limits and cancellation.
4. Connect private OCI registry and immutable image provenance.
5. Implement runtime scheduler adapter (Kubernetes first; portable adapter for Nomad).
6. Add domains/TLS, managed databases/storage, logs/metrics, backups/restore and usage metering.
7. Provision staging capacity, complete security review, and then production acceptance.

## Hosting portability and provisioning corrections

- Corrected `render.yaml` to use Render's supported root-level `services` and `databases` resources; the previous nested `projects/environments` structure was not a valid Render Blueprint.
- Configured a private control-plane service and private PostgreSQL 16 database in Ohio, with independently generated service credentials and an operator-supplied DNA public verification key.
- Added PostgreSQL URL normalization for the psycopg 3 driver included in the application dependencies.
- Added a dedicated GitHub Actions workflow for control-plane and DNA tests; the latest workflow revision provisions PostgreSQL 16 as a CI service and runs the suite against it.
- Added `MAL-GALAXY/ops/RENDER-PROVISIONING.md` with provisioning and acceptance steps.
- These are repository-side deployment preparations only. Render provisioning, billing approval, live startup, and internal connectivity are not yet verified. GitHub Actions CI is verified separately (run #86).


## First-host infrastructure package
- Added `MAL-GALAXY/infra/README.md`: first-host architecture, staging bring-up sequence, release gates, safety boundaries and Proxmox expansion path.
- Added `MAL-GALAXY/infra/.env.example`: placeholder-only environment template; no real secrets committed.
- Re-read both new files and the existing Compose file from `mal-galaxy/release-1` after commit.
- This is a repository implementation milestone only. No VM, cloud account, DNS, public IP, reverse proxy, production runtime or build worker was provisioned. A real host and account-owner configuration are still required.


## Platform implementation contract — 2026-12-31

- Added `MAL-GALAXY/architecture/PLATFORM-IMPLEMENTATION-PLAN.md` defining the target control plane, OIDC/MFA identity, tenant isolation, disposable rootless BuildKit builders, private OCI registry, GALAXY DNA release admission, Kubernetes runtime, public gateway, domain verification, TLS, and production acceptance tests.
- This is an architecture and security contract, not a claim that those services are implemented or provisioned.
- Current blockers remain: PostgreSQL concurrency and Compose CI acceptance; provisioned compute; production identity and tenancy; isolated build and registry; runtime scheduler; gateway/domain/TLS; operational recovery and independent security review.
- Public ingress remains intentionally disabled until all mandatory security and operational gates pass.

## Latest CI verification — 2026-12-31 (supersedes earlier pending CI notes)

- GitHub Actions run **#107** (run ID `52957950180`) completed with overall job conclusion **success**.
- Verified steps: dependency installation; infrastructure bootstrap shell syntax; control-plane compilation; control-plane and GALAXY DNA tests; Docker Compose configuration validation; private API + PostgreSQL stack build/start and HTTP health smoke test.
- Cleanup completed successfully, including stopping the Compose containers.
- Workflow run: https://github.com/jemeilljones74-blip/Googooo/actions/runs/52957950180
- This verifies the CI environment and the tested private stack only. It does not verify a separately provisioned production host, isolated source-code builder, private OCI registry, runtime scheduler, public gateway, custom domain, TLS, or live customer application.
- Next implementation focus: turn the currently documented isolated-builder contract into a separately deployed rootless build executor. Do not execute untrusted repository source in the control-plane container or on a privileged host worker.

## Private OCI registry development milestone — 2026-12-31

- Added an opt-in Docker Distribution 2.8 registry service to the Compose stack under the `registry` profile.
- Registry storage uses a dedicated persistent Docker volume; host port 5000 is bound to loopback only; the service shares the private Compose control network.
- Added bcrypt htpasswd authentication configuration. Credentials are generated on the host/CI and mounted read-only; local auth files and registry data are excluded from Git.
- Added registry operator instructions and explicit TLS/tenant-authorization/secret-management production limitations.
- Extended GitHub Actions Compose smoke test to create ephemeral registry credentials, validate the registry-profile Compose configuration, start the registry, and verify authenticated `/v2/` access.
- New files: `MAL-GALAXY/registry/config.yml`, `MAL-GALAXY/registry/README.md`.
- Compose, CI, and ignore updates are committed. The registry integration test result is pending the new CI run; no registry service is claimed running outside CI.
- This is a single-node development/staging registry, not yet a production multi-tenant registry. TLS, per-tenant authorization, automated credential rotation, and managed secret storage remain release gates.

## Verified CI run #128 — 2026-12-31

- Workflow run ID: `52987057078`
- Commit tested: `838467f5bec524ac4d14d1b446bb65d9cdd2c24b`
- Overall job conclusion: **success**.
- All 10 substantive steps completed successfully, including dependency install, shell syntax checks for host and registry bootstrap, Python compilation, control-plane and GALAXY DNA tests, Compose config validation, private PostgreSQL/API stack smoke test, and container cleanup.
- Evidence: https://github.com/jemeilljones74-blip/Googooo/actions/runs/52987057078
- This is CI evidence only. It does not prove a persistent production deployment or the existence of an isolated build executor, multi-tenant identity, runtime scheduler, public gateway, custom domain, or live application.
- Next gate remains implementation and adversarial testing of the disposable rootless build executor, followed by private registry integration and runtime admission. Keep public ingress disabled until user identity, tenant isolation, and runtime isolation are independently tested.
