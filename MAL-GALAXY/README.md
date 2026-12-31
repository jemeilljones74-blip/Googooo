# MAL GALAXY — Release 0.4

Owner: Jemeill Llamar Jones  
Enterprise: MANSA AURUM LUMEN VENTURES, INC.

MAL GALAXY is an independent application platform initiative. Its source, release branch, architecture and operations are separate from LUMEN.

## Implemented in this release
- Persistent application registry using SQLAlchemy (SQLite for local development; PostgreSQL through DATABASE_URL).
- Application registration/list/delete API and dashboard.
- Deployment request queue and deployment history.
- Authenticated worker claim/result endpoints using a shared worker token.
- Immutable OCI image digest validation (sha256 digest format).
- Deployment event history and queued/building/image_ready/build_failed/cancelled states.
- Cancellation endpoint for queued/building jobs.
- Signed release DNA verification and admission checks for worker-reported images.
- Security response headers, request correlation IDs, and structured security audit events.
- Separate liveness (`/health`) and database readiness (`/ready`) probes.
- API test suite and CI workflow (latest run status must be verified separately).

## Run locally
From the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r MAL-GALAXY/requirements.txt
cd MAL-GALAXY/control-plane
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Process liveness is at /health; database-backed readiness is at /ready. API documentation is at /docs in development mode.

## Hybrid infrastructure target
- MAL-owned control plane and product code.
- Dedicated compute nodes for isolated builds and application runtime.
- MAL-controlled object storage/registry and PostgreSQL data services.
- Optional owned physical servers added as capacity, not as a requirement for the first deployment.

## Worker protocol
Set MAL_GALAXY_WORKER_TOKEN to a long random secret in the control-plane environment. A trusted worker sends it in the X-Worker-Token header to POST /internal/worker/claim and POST /internal/worker/deployments/{id}/result.

The current worker API is a queue contract, not a build executor. A worker must not be connected until it runs each build in a disposable, resource-limited, unprivileged sandbox. Never mount the host Docker socket into untrusted build jobs. Do not put tokens or application secrets in Git.

## Current verified scope and outstanding production gates
This release implements control-plane records, an authenticated build-queue protocol, signed release-DNA admission, security audit/correlation primitives, and database-backed readiness. It does not yet build source repositories, publish images, launch live containers, provision databases, route custom domains, issue TLS certificates, or provide production user authentication/tenant isolation. The dashboard/API is a development foundation and must not be exposed publicly until authentication, authorization, rate limiting, CSRF/CORS policy, secret management and security review are complete.

Next platform milestones: sandboxed BuildKit workers; OCI registry; runtime scheduler (Kubernetes or Nomad); ingress/DNS/TLS; user/org RBAC; vault-backed environment secrets; log/metrics pipeline; persistent volumes and database provisioning; backups/restore; usage metering and capacity controls.
