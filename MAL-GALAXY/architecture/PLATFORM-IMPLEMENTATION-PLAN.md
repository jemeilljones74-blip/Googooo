# MAL GALAXY platform implementation contract

This plan is the engineering contract for the independent MAL GALAXY platform. It is separate from LUMEN.

## Target service layout

- Control plane: FastAPI + PostgreSQL; private network only.
- Identity: OIDC login, MFA enforced by identity provider, server-side sessions, organization membership and scoped RBAC.
- Build plane: disposable rootless BuildKit workers, one isolated execution sandbox per job, strict CPU/memory/PID/disk/time limits, restricted egress and no host Docker socket.
- Registry: private OCI registry with TLS, scoped robot credentials, immutable digest references and retention policy.
- Release security: GALAXY DNA Ed25519 provenance, SBOM, vulnerability scan, signature verification and admission policy.
- Runtime: Kubernetes namespace per tenant (or stronger isolation for untrusted workloads), restricted pod security, quotas, network policies, workload identity and rollout/rollback controller.
- Gateway: separate Envoy/Traefik ingress, domain ownership challenges, automated ACME certificates, per-app routing, rate limits and request limits.
- Operations: metrics, structured logs, alerting, encrypted off-host backups and restore tests.

## Non-negotiable security boundaries

1. Never mount the host Docker socket into a build worker or application.
2. Never run untrusted build source in the control-plane container.
3. Do not expose admin, worker, database, registry-management or cluster API ports publicly.
4. Tenant ID must be derived from authenticated identity, never accepted as authoritative from a request body.
5. Every application, deployment, secret, domain, log and billing query must enforce tenant ownership in the database and service layer.
6. Runtime admission must reject images without a verified GALAXY DNA attestation and immutable digest.
7. Registry and DNS credentials must be short-lived/scoped and stored in a secret manager.
8. Public ingress remains disabled until identity, tenant isolation, runtime policy and external security review pass.

## Build worker contract

The control plane issues a leased job with a pinned repository commit. A dedicated worker checks out that exact commit, builds in a disposable rootless BuildKit sandbox, emits an OCI image digest and SBOM, signs a GALAXY DNA manifest using a protected signing service, pushes to the private registry, and submits digest plus attestation to the control plane. A worker must never receive the DNA private signing key. Job credentials are short-lived and scoped to one repository and one build.

## Runtime contract

The scheduler accepts only a deployment whose image digest is immutable, whose DNA manifest verifies against the active trust root, whose SBOM and scan policy pass, and whose tenant quota permits the requested resources. It creates an isolated workload, service and gateway route; monitors readiness; and supports rollback to the previous admitted digest. A queued job or successful image build is not a live deployment.

## Delivery milestones and acceptance evidence

### M0 — stable foundation
- [ ] PostgreSQL concurrency test passes on PostgreSQL 16.
- [ ] Compose build/start/health/teardown CI passes.
- [ ] Migrations are repeatable and backup/restore is demonstrated.

### M1 — secure identity and tenancy
- [ ] OIDC login, MFA policy, session rotation and logout.
- [ ] Organization membership and scoped roles.
- [ ] Database-level tenant scoping and cross-tenant negative tests on every resource.
- [ ] Audit trail and rate limits.

### M2 — isolated build and registry
- [ ] Rootless disposable builder with resource and egress controls.
- [ ] Private OCI registry with TLS and scoped credentials.
- [ ] SBOM and image scan.
- [ ] GALAXY DNA signing service and admission verification.
- [ ] End-to-end test from pinned source commit to signed registry digest.

### M3 — runtime and scheduler
- [ ] Provisioned Kubernetes cluster and worker nodes.
- [ ] Per-tenant isolation, quotas and default-deny network policy.
- [ ] Scheduler, readiness checks, logs, metrics, restart and rollback.
- [ ] End-to-end test from admitted image to healthy isolated workload.

### M4 — public gateway and domains
- [ ] Separate public gateway, ownership-verified custom domains and automated TLS.
- [ ] Tenant routing isolation and abuse/rate controls.
- [ ] External security review and recovery drill.
- [ ] Explicit operator approval before opening public access.

## Current verified status

The repository contains a FastAPI control-plane prototype, PostgreSQL deployment queue, worker lease endpoints, signed GALAXY DNA manifest utilities, and a private Docker Compose control-plane/database stack. Infrastructure bootstrap and launch-gate documentation are committed.

Not yet verified or provisioned: a production Linux host, isolated build workers, private OCI registry, Kubernetes runtime, OIDC/MFA identity, tenant isolation, public gateway, custom-domain automation, production secret manager, off-host recovery, or a live public application. No production credentials or provider resources are created by this document.
