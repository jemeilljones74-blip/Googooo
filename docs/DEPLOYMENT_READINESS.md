# LUMEN CAD — Deployment and Production Readiness

**Current application:** Python 3 / Streamlit  
**Container port:** 8501  
**Health endpoint:** `/_stcore/health`  
**Status:** Deployable development container; not yet approved for public paid-customer onboarding.

## Supported deployment shape

Run the supplied Docker image on a managed container host that supports a persistent volume, HTTPS termination, environment secrets, health checks, and resource limits. The container starts Streamlit on `0.0.0.0:8501` and includes COLMAP and OpenSCAD. A host that only runs JavaScript edge Workers is not a compatible runtime for this Python/Streamlit process. Do not configure this image as a Cloudflare Worker. Use a container-capable service or a VM/container platform instead.

Build and run locally:

```bash
docker build -t lumencad:dev .
docker run --rm -p 8501:8501 lumencad:dev
```

Open `http://localhost:8501`. Confirm health with:

```bash
curl --fail http://localhost:8501/_stcore/health
```

For a hosted container, configure the platform to:
- build from the repository's Dockerfile;
- expose TCP port 8501 behind HTTPS;
- use `/_stcore/health` as the HTTP health check;
- set CPU, memory, request, and execution-time limits appropriate for COLMAP workloads;
- mount a persistent encrypted volume only for explicitly approved development data;
- keep backups, logs, and uploads in access-controlled storage with retention limits.

## Required production gates

Do not enable public paid-customer onboarding until each gate is implemented and independently verified.

1. **Repository and IP controls**
   - Move proprietary source, designs, test assets, and internal documents to a private repository before placing additional confidential material in Git.
   - Review Git history and repository artifacts for information that should not be public. Making a repository private does not erase copies already cloned or cached.
   - Keep credentials, customer uploads, and private CAD deliverables out of source control.

2. **Identity and tenant isolation**
   - Integrate a supported authentication provider.
   - Derive account and tenant IDs only from verified server-side identity claims.
   - Enforce tenant ownership on every project, artifact, job, and usage query.
   - Add authorization tests for cross-account access and session expiry.

3. **Durable customer data**
   - Replace local SQLite development registries with managed database and object storage designed for concurrent production use.
   - Encrypt data in transit and at rest; define retention, deletion, backup, restore, and incident-response procedures.
   - Never store uploaded source files in a shared local container filesystem as the production system of record.

4. **Billing and entitlements**
   - Select a payment provider and implement server-verified webhook processing, signature validation, replay protection, idempotency, cancellation, refunds, and reconciliation.
   - Resolve plan entitlements from verified server-side subscription state. A browser button or client-supplied plan name must never unlock paid features.
   - Keep multi-view reconstruction and on-screen review free. Gate paid exports and Studio-only features according to the approved product plan.
   - Do not charge for failed, cancelled, or duplicate jobs. Display pricing and usage units before any billable action.
   - Keep checkout disabled until provider credentials, policies, customer support, and required legal review are in place.

5. **Compute and file safety**
   - Run geometry and reconstruction jobs in isolated, resource-limited workers.
   - Enforce file type, byte, image-count, pixel-count, CPU, memory, and wall-clock limits.
   - Scan and validate uploads; use generated server-side filenames; do not execute uploaded content.
   - Treat inferred meshes as review artifacts, not manufacturing certification.

6. **Operational controls**
   - Configure managed secrets; never paste secrets into source files, GitHub issues, or chat.
   - Add structured logs without image contents or sensitive customer geometry.
   - Add metrics, alerting, rate limits, abuse controls, and documented incident response.
   - Perform dependency, container, application, and authorization security reviews.
   - Test backup restoration and disaster recovery before onboarding customers.

## Current verified boundary

The repository includes a Dockerfile, a Streamlit health endpoint, and a GitHub Actions workflow that runs unit tests, an image-to-STL integration check, a container build, and a container health smoke test. A passing workflow is evidence for those checks only; it does not establish tenant isolation, secure hosted storage, billing correctness, production security, or manufacturing suitability.

The local workspace and usage ledger are development components. They do not provide authenticated customer accounts, production-grade multi-tenant isolation, or a payment system. No paid plan should be represented as active until those integrations are deployed and tested.


## Deployment provider decision — 2026-12-24

The Cloudflare Git integration reported the preview for commit `e2c60cf8a3101e22a5390238571c099a7e131326` as **Failed / Not deployed**. This repository's application entrypoint is Python/Streamlit and its supported runtime is the Docker image listening on port 8501. A JavaScript edge Worker is not a compatible runtime for this process. Do not interpret the Cloudflare preview as a deployed LUMEN CAD application or attempt to resolve it by publishing the local SQLite workspace.

**Selected deployment interface:** a managed container service or VM/container platform that supports the repository Dockerfile, HTTPS ingress, environment secret injection, health checks, persistent managed services, resource limits, and private networking. The host must expose the container's port 8501 behind HTTPS and probe `/_stcore/health`.

**Current evidence:** GitHub Actions runs `51673765659` and `51673759673` completed successfully for commit `e2c60cf8a3101e22a5390238571c099a7e131326`. Those checks include repository test/build steps, not a live deployment. No production container host or live Supabase project has been configured or verified. Keep production mode fail-closed and checkout disabled until live acceptance gates pass.


## Implementation audit — 2026-12-24

This audit distinguishes repository code from a live production service.

### Present in source
- Supabase Auth token-verification adapter exists in `src/lumencad/auth_supabase.py`. It requires `SUPABASE_URL` and `SUPABASE_ANON_KEY` at runtime and verifies tokens against Supabase Auth. The Streamlit login/session wiring and live identity-provider configuration still require deployment verification.
- Private Storage adapter exists in `src/lumencad/private_storage.py`. It validates selected file types and scopes object keys through a `UserProjectStore`. Its own module documentation explicitly says signature checks are not malware scanning; quarantine/scanning remains required before parsing.
- Server-side entitlement definitions exist in `src/lumencad/entitlements.py`. They require a trusted billing adapter as source; no payment provider or webhook verifier is configured. Paid entitlements must therefore remain unavailable.
- Free plan includes multi-view reconstruction; paid plans include exports and advanced features according to the server-side plan matrix.

### Release blockers that cannot be completed by repository edits alone
1. Apply and review the Supabase tenant/RLS and private-bucket migration in an owner-controlled project; execute cross-account denial tests against the live service.
2. Configure Auth provider, MFA policy, redirect URLs, secret injection, and live sign-in/sign-out/session-expiry tests.
3. Provision private bucket and managed encryption/retention settings; add isolated malware-scanning and geometry workers with resource limits.
4. Select and configure a container host for the Docker image; attach HTTPS, health monitoring, logs, alerts, backups, and tested restore.
5. Select a payment provider; implement signed webhook verification, idempotency, subscription lifecycle, reconciliation, refunds, and server-side entitlement tests. Keep checkout disabled until then.
6. Change repository visibility and enable branch protection/review controls through the owner account before confidential work is stored here. The repository is currently public.

### Current release decision
**Not production approved.** The latest successful GitHub Actions checks validate repository tests/build/container smoke tests only. The pull request remains open and draft. Do not onboard customers, accept confidential files, claim production-grade security, or collect payment until the above live acceptance gates are evidenced.
