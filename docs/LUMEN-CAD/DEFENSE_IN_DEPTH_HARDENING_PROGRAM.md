# LUMEN CAD — Defense-in-Depth Hardening Program

**Owner:** Jemeill Llamar Jones  
**Workstream:** LUMEN CAD production security  
**Branch:** `security/lumencad-defense-in-depth`  
**Baseline:** `main` at audit start  
**Record date:** 2026-12-25  
**Policy:** Preserve the working production deployment. All security changes are staged on this branch, tested, reviewed, and promoted only after evidence is green.

## Objective

Implement layered, independently testable protections across identity, authorization, data persistence, file handling, deployment, dependencies, and recovery. “Quadruple hardened” means four defense layers with explicit tests and operational evidence; it is not a claim of invulnerability or a substitute for an independent penetration test.

## Current verified baseline

- The owner reports completing Google sign-in and returning to a working LUMEN CAD app.
- Railway deployment was previously reported as successful.
- Streamlit OIDC configuration is materialized from Railway runtime variables by `docker-entrypoint.sh`; generated secrets file is mode 0600.
- `require_authenticated_user` gates the main application before project storage is opened.
- Project persistence uses issuer/subject-derived owner keys and owner-scoped SQL reads.
- Artifact reads verify byte length and SHA-256.
- Backup restore validates archive structure, names, counts, sizes, and artifact hashes; signed Project DNA backups require a trusted public key.
- Existing GitHub Actions checks run unit tests, image-to-STL integration, container build, and a container health smoke test.

The owner's successful sign-in report is recorded as user-confirmed behavior. It is not represented as an independent audit of Google Cloud settings or a penetration test.

## Initial source review — findings to address

### H1 — Identity-provider trust is implicit
The principal parser accepts any non-empty issuer string from claims already verified by Streamlit. The configured provider is Google, but the application does not independently enforce an explicit issuer allowlist at its application boundary. Add a configured issuer policy and tests for unexpected issuers, while deriving accepted issuer values from the selected OIDC metadata and documenting Google's supported issuer forms.

### H2 — Upload validation is not uniformly enforced at persistence boundary
The image helper enforces image signatures and a 25 MiB limit, and backup restore has archive limits. The general `ProjectStore.add_artifact` boundary accepts arbitrary byte payload sizes and content-type strings. Add configurable hard limits and strict metadata validation at the storage boundary so future callers cannot bypass UI validation.

### H3 — Audit-chain append behavior needs concurrency and file-integrity controls
The HMAC audit helper reads the last line and appends without an inter-process lock, strict malformed-tail handling, or explicit restrictive file permissions. Concurrent writers can fork the chain. Add serialized append behavior, safe file creation/permissions, malformed-log failure behavior, and tests for tampering and concurrent append semantics. For hosted production, ship security events to separately administered append-only storage.

### H4 — Restore workflow is not transactional across project and artifact writes
The UI creates a project then adds artifacts one by one. A mid-restore failure can leave a partially restored project. Add a storage-level atomic restore operation or explicit rollback with tests; preserve originals and report partial failure precisely.

### H5 — Authentication and security test coverage is narrow
Current auth tests cover issuer/subject presence and expiration basics. Add tests for boolean/non-numeric timestamps, not-before boundaries, whitespace, unexpected issuer, expired sessions, logout control, and missing/malformed provider configuration. Add authorization-isolation tests across two distinct principals.

### H6 — Runtime and dependency supply-chain controls need explicit evidence
The Docker build currently uses a floating Ubuntu tag and unpinned dependency ranges. Introduce dependency auditing, image/package inventory, least-privilege runtime user, pinned base-image digest or controlled update policy, and CI security checks. Do not perform blind upgrades in production.

## Four-layer hardening architecture

1. **Layer 1 — Identity and session:** provider issuer policy, OIDC configuration validation, secure cookie secret handling, session expiry/logout tests, no sensitive error disclosure.
2. **Layer 2 — Authorization and persistence:** issuer+subject ownership enforcement on every operation, cross-user isolation tests, transaction boundaries, least-privilege database/object-store credentials.
3. **Layer 3 — Input and artifact integrity:** upload size/type validation at service boundaries, archive decompression/resource limits, safe names, hashes, signed manifests, resource/time limits for image and geometry processing.
4. **Layer 4 — Runtime, delivery, and recovery:** non-root container, security headers/proxy configuration review, dependency and container scans, secret scanning, backups/restore drills, audit log shipping, monitoring and incident runbook.

## Execution gates

- **Gate A — Baseline:** record current branch/head, production deployment and CI evidence; do not change production secrets.
- **Gate B — Code hardening:** implement small changes on this branch with regression tests.
- **Gate C — CI and static checks:** unit/integration tests, dependency audit, secret scan, container scan, configuration checks.
- **Gate D — Staging validation:** deploy to a separate staging environment; verify Google sign-in, logout, protected routes, cross-user isolation, uploads, backup/restore, and health.
- **Gate E — Production promotion:** only after staging evidence is green and owner approval; deploy one reviewed commit and verify rollback readiness.

## Acceptance criteria

- Unauthenticated requests cannot access protected workspace or project data.
- Authenticated identities are bound to the configured provider and stable issuer/subject pair.
- One user's project, revision, and artifact identifiers cannot be used to read another user's data.
- Upload and restore limits are enforced below the persistence boundary.
- Malformed or tampered backups/audit logs fail closed without overwriting existing data.
- Restore is atomic or reliably rolled back.
- No secrets appear in logs, source, CI output, or generated artifacts.
- Container runs as a non-root user with only required filesystem access.
- CI reports reproducible test and security-scan outcomes.
- Backup recovery and rollback procedures are tested and documented.

## Change control

No direct production mutation is authorized by this hardening plan. Changes are made on the hardening branch, independently tested, and promoted only after review. Never claim “quadruple secure,” “unhackable,” or complete hardening solely because CI passes.
