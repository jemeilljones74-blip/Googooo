# BUILD ONE — MAL GALAXY Platform Architecture

**Mission:** Build one open-ended creation platform that helps people build, innovate, create, discover, and contribute.

**Product boundary:** BUILD ONE is the product vision for MAL GALAXY. MAL GALAXY remains an independent platform and repository area, separate from LUMEN and every other MAL initiative.

**Decision status:** Research-backed target architecture; not a claim that the components described below are already deployed.

## 1. Product definition

MAL GALAXY should be more than an application host. It should provide one coherent path from an idea or source repository to a working, observable, shareable application:

1. **Build** — import a repository or start from a supported project template.
2. **Innovate** — experiment in isolated development workspaces, preview changes, and iterate safely.
3. **Create** — turn source into versioned, immutable artifacts and deployable applications.
4. **Discover** — search and browse public projects, templates, reusable components, documentation, and verified releases.
5. **Contribute** — propose changes, report issues, collaborate on projects, and publish improvements under clear project permissions.

The platform must preserve portability: projects, artifacts, deployment definitions, and telemetry should not depend on one hosting provider's proprietary format.

## 2. Recommended architecture

Use a modular control plane with replaceable infrastructure adapters and a separately secured execution plane.

### A. Control plane

Keep the existing FastAPI control plane as the initial API foundation. Evolve it into independently testable modules:

- Identity and organizations: users, organizations, memberships, MFA, sessions, and recovery.
- Authorization: organization/project roles, scoped service identities, and least-privilege policies.
- Project catalog: repositories, templates, environment configuration references, collaborators, and project visibility.
- Build orchestration: durable jobs, leases, retries, cancellation, quotas, and idempotency.
- Release admission: signature, provenance, digest, policy, and vulnerability checks.
- Deployment orchestration: desired state, rollout status, health checks, rollback, and traffic routing.
- Audit and policy: append-only event export, approvals, retention, and security policy decisions.

The control plane must never execute repository code and must never mount a host container-engine socket for a build worker.

### B. Build execution plane

Use a disposable, isolated environment for every build. Preferred high-assurance path:

- A dedicated worker host or worker pool, separated from the API/database host.
- Firecracker microVM isolation where the host supports KVM and operational requirements justify it.
- Rootless BuildKit inside the isolated worker environment for OCI image construction.
- A clean environment for each job; destroy it after completion.
- CPU, memory, disk, process, wall-clock, and output-size limits.
- Default-deny inbound networking; tightly controlled egress with metadata-service and private-control-plane access blocked.
- Short-lived, job-scoped credentials; never expose control-plane, registry-admin, signing, or tenant secrets to build scripts.
- Cancellation must terminate the sandbox and clean up temporary resources.
- Build caches must be partitioned by trust boundary and must not allow untrusted tenants to poison trusted release inputs.

**Important:** Rootless execution is defense in depth, not a complete sandbox. A rootless builder must still be isolated from the host, control plane, other tenants, and sensitive networks. Firecracker also requires host-level network filtering and production hardening; microVMs are not a substitute for patching, limits, and careful host configuration.

### C. Artifact and release supply chain

Adopt OCI-compatible artifacts and immutable digests.

For each release, retain:

- Source repository and exact commit.
- Build definition and resolved inputs.
- Builder identity and build environment identity.
- Artifact name, media type, and immutable digest.
- Software bill of materials (SBOM).
- Vulnerability and policy scan results.
- Signed provenance and MAL GALAXY DNA release manifest.
- Signature verification result and audit event.

Use Sigstore/Cosign-compatible signing and verification for OCI artifacts. Keep MAL GALAXY DNA as the platform's additional release-policy and provenance layer, not as a replacement for established artifact formats. Verify signatures and provenance at admission and again before runtime rollout. Deploy by digest, never by a mutable tag such as `latest`.

### D. Runtime and infrastructure plane

Start with an adapter interface, not a hard-coded cloud provider:

- **Initial scheduler target:** Kubernetes, because it provides a mature workload API, scheduling, service discovery, health probes, and policy integration.
- **Alternative adapters:** allow future Nomad, managed-container, and MAL-owned server capacity without changing the project API.
- Separate build workloads from production workloads.
- Apply per-tenant quotas, network policies, resource requests/limits, workload identities, and secret references.
- Use rolling or blue/green releases with health-gated promotion and automatic rollback.
- Provide persistent volumes and managed database services only through explicit, scoped provisioning workflows.

The first production deployment should use one well-understood provider and region. Portability belongs in the interfaces and artifact formats; operating many clouds on day one would add cost and operational risk before the product is proven.

### E. Ingress and developer experience

Expose a consistent project experience:

- Project dashboard and API.
- Build logs and deployment events.
- Preview URLs for non-production deployments.
- Managed TLS and custom domains.
- Environment and secret management with masked values and audit trails.
- Runtime logs, metrics, traces, health, and restart controls.
- Rollback and deployment history.
- Usage and quota visibility.

Use OpenTelemetry conventions for traces, metrics, and logs so the platform can change observability backends without rewriting application instrumentation.

### F. Discovery and contribution layer

Treat discovery and contribution as first-class product capabilities, not add-ons:

- Searchable catalog for projects, templates, components, and documentation.
- Project pages with version history, release provenance, maintainers, license, and contribution instructions.
- Public/private visibility controlled by project owners.
- Issue and change proposal workflows with review and approval.
- Contribution attribution and changelogs.
- Template publishing with version pinning and security scanning.
- Abuse reporting, moderation, and takedown process for public content.

Do not execute public contributions automatically in trusted release pipelines. Forks and pull requests must build in isolated, untrusted contexts and require maintainer approval before release credentials or production deployment are available.

## 3. Security model — GALAXY DNA

GALAXY DNA should evolve from release-manifest verification into a layered security and integrity system:

1. **Identity DNA:** authenticated users, organizations, workload identities, and scoped permissions.
2. **Project DNA:** ownership, repository binding, branch and commit policy, project configuration history.
3. **Build DNA:** immutable build inputs, isolated builder identity, build logs, SBOM, and provenance.
4. **Artifact DNA:** content digest, signature, signer identity, vulnerability results, and release manifest.
5. **Deployment DNA:** approved artifact digest, target environment, rollout policy, runtime identity, and health evidence.
6. **Audit DNA:** tamper-evident event chain exported to separately permissioned storage with retention and independent integrity checks.

Security gates:

- Deny release if source identity, digest, signature, or provenance do not match.
- Deny deployment if policy checks fail or artifact identity changes.
- Never give build jobs access to production secrets.
- Require tenant isolation at both API authorization and execution-plane boundaries.
- Use rate limits, quotas, abuse detection, dependency scanning, secret scanning, and patch management.
- Test backup restoration and incident response; a backup that has never been restored is not a verified recovery system.

## 4. Engineering decisions and why

| Area | Recommended choice | Reason |
|---|---|---|
| Control API | Keep FastAPI initially | Builds on the current code and avoids a needless rewrite |
| Database | PostgreSQL | Durable concurrent queue and relational ownership model |
| Job delivery | Database-backed leases first; event bus later | Correctness before distributed complexity |
| Build | Rootless BuildKit inside disposable isolation | OCI-compatible builds with reduced privilege |
| Strong isolation | Firecracker microVM worker pool where supported | Stronger boundary for untrusted multi-tenant code |
| Artifact format | OCI image and digest | Portable and interoperable |
| Signing | Sigstore/Cosign plus GALAXY DNA | Verifiable artifact identity and platform-specific policy |
| Runtime | Kubernetes adapter first | Mature scheduler and deployment primitives |
| Telemetry | OpenTelemetry | Backend-neutral observability |
| Infrastructure | Provider adapters and hybrid capacity | Avoid lock-in while retaining a practical first deployment |

## 5. Critical gaps in the current implementation

Repository inspection on 2026-12-31 confirms that the existing branch has an API, application registry, deployment queue, worker claim/result endpoints, digest checks, and signed GALAXY DNA manifest verification.

It does **not** yet provide a production build or runtime service. The following are release blockers:

- Worker claims have no lease token, lease expiry, heartbeat, or safe reclaim after worker loss. A job can remain in `building` indefinitely.
- The claim path uses row locking intended for PostgreSQL; SQLite does not provide equivalent `SKIP LOCKED` concurrency semantics.
- There is no actual isolated builder connected to the worker contract.
- There is no private OCI registry or independent signing service connected.
- There is no runtime scheduler, ingress, application URL, or rollout controller.
- The current service-token model is not end-user identity, MFA, organization RBAC, or tenant isolation.
- The audit ledger is not independently immutable or externally anchored.
- There is no production observability, metering, tested backup/restore, or incident-response integration.
- The current hosting blueprint has not been provisioned or verified as a live service.

These gaps must remain visible in release status; documentation or a queued job must never be represented as a completed build or live deployment.

## 6. Delivery sequence

### Gate 0 — Make the control plane reliable
- Verify current CI and local container/database smoke tests.
- Add PostgreSQL-backed atomic job leasing, lease tokens, heartbeats, expiry, retries, idempotency, and worker identity.
- Add state-transition tests, duplicate-claim tests, worker-crash recovery tests, and cancellation race tests.
- Add database migrations rather than relying on schema creation at process startup.
- Add user identity, organization membership, project roles, and tenant-isolation tests.

**Exit evidence:** CI passes; concurrent workers cannot claim the same job; expired leases recover safely; authorization tests prove cross-tenant access is denied.

### Gate 1 — Build a secure artifact
- Provision a dedicated worker host or isolated worker service.
- Run one build per disposable sandbox.
- Implement bounded resource and network policies.
- Connect a private OCI registry.
- Generate SBOM and provenance; sign artifacts; verify them before acceptance.
- Keep signing authority outside the build sandbox.

**Exit evidence:** a deliberately hostile test build cannot access control-plane secrets, another tenant's data, or the host; accepted artifacts have verified digest, signature, SBOM, and provenance.

### Gate 2 — Run an application
- Implement Kubernetes runtime adapter.
- Deploy only admitted image digests.
- Add health-gated rollout, logs, metrics, restart, rollback, and resource quotas.
- Add ingress, TLS, and preview environments.

**Exit evidence:** a sample app can be built, admitted, deployed, reached through HTTPS, observed, rolled back, and recovered after a worker or runtime failure.

### Gate 3 — Open the creation ecosystem
- Publish templates and project catalog.
- Add search, project pages, versioned releases, issues, and contribution reviews.
- Add public/private project controls, abuse handling, and maintainer approval gates.
- Publish APIs and SDKs with clear versioning.

**Exit evidence:** an independent contributor can create a project, submit a change, receive a safe isolated build, and publish a verified release with attribution.

### Gate 4 — Scale hybrid infrastructure
- Add provider and on-premises capacity adapters.
- Add placement policy, capacity scheduling, quotas, metering, and cost controls.
- Test regional failure, restore, key rotation, and disaster recovery.
- Complete external security assessment before broad public onboarding.

## 7. Research basis

This architecture is grounded in the following primary technical references:

- SLSA Build requirements: build platforms need both isolation and provenance generation.
- SLSA Build platform assessment: untrusted build environments must be isolated from the control plane and from each other; assess caches, outputs, external parameters, and build environments.
- Kubernetes multi-tenancy guidance: enforce least privilege and tenant isolation across control and data planes.
- BuildKit rootless documentation: rootless mode reduces privilege but has important networking and kernel constraints.
- Firecracker design and production host guidance: microVMs can provide strong workload isolation, but require host hardening, seccomp, resource limits, patching, and network filtering.
- OCI Image Specification: standard image manifests and content-addressable digests enable portable artifact identity.
- Sigstore/Cosign: sign and verify container artifacts and attestations.
- NIST SP 800-218 SSDF: integrate secure development practices throughout the software lifecycle.
- OpenTelemetry: standardize traces, metrics, and logs independently of the backend.

## 8. Acceptance principle

A feature is not complete because an endpoint exists or a deployment is queued. It is complete only when implementation, automated tests, security controls, operational evidence, and documented limitations agree.

**BUILD ONE — Build. Innovate. Create. Discover. Contribute.**
