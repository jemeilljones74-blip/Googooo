# MAL GALAXY Public Launch Gates

Status: **not approved for public exposure**. This document is an operator checklist, not evidence that cloud resources, DNS, or a service have been provisioned.

## Why the current control plane must stay private

The current Compose stack intentionally binds the API to `127.0.0.1:8000`. Its administrative and worker APIs still rely on shared service tokens. It does not yet have end-user authentication, MFA, organization-scoped RBAC, tenant isolation, CSRF protections, a production rate-limit/WAF layer, or a deployed isolated application runtime. A reverse proxy in front of this API would not make it safe for public multi-tenant use.

## Infrastructure inputs an authorized account owner must supply

- A Linux host or VM running a supported Ubuntu LTS release, with capacity sized for the intended workload.
- A provider account and approved billing method, or owned physical server hardware.
- A reserved public IP address and a domain the operator controls.
- A DNS provider account with permission to create A/AAAA or CNAME records.
- An approved secret-management method and recovery contact.
- A separate, disposable build-worker environment; never execute untrusted source in the control-plane host or container.

Never put provider API tokens, DNS tokens, SSH private keys, database passwords, signing private keys, or admin/worker tokens in source control, issue comments, chat, or CI logs.

## Staged acceptance

### Gate 1 — private host
- [ ] Host owner and provider are confirmed.
- [ ] SSH public-key access works; root/password SSH is disabled.
- [ ] Firewall permits only required management access.
- [ ] Docker and Compose versions are recorded.
- [ ] The private Compose stack starts from a clean host.
- [ ] API health check succeeds locally.
- [ ] PostgreSQL data survives a container restart.
- [ ] An encrypted off-host backup is created and restored in a separate test environment.

### Gate 2 — control-plane production security
- [ ] Replace shared service-token-only admin access with end-user identity and MFA.
- [ ] Implement organization-scoped roles and enforce tenant ownership on every database query and object lookup.
- [ ] Add CSRF protection, secure session cookies, rate limits, audit export and alerting.
- [ ] Provision signing keys in a KMS/HSM or equivalent protected signing service.
- [ ] Complete independent security review and threat-model tests.
- [ ] Verify the PostgreSQL concurrent-claim test and full Compose smoke test in CI.

### Gate 3 — application execution
- [ ] Implement disposable rootless builder workers with CPU, memory, disk, process and execution-time limits.
- [ ] Restrict build network egress and use short-lived scoped repository credentials.
- [ ] Push only to a private OCI registry.
- [ ] Generate SBOM and provenance; scan and sign immutable image digests.
- [ ] Enforce GALAXY DNA attestation before runtime admission.
- [ ] Implement scheduler, per-tenant runtime isolation, quotas, health checks, logs, metrics, restart and rollback.

### Gate 4 — public gateway and domains
- [ ] Deploy a dedicated gateway separate from the control plane.
- [ ] Route only to admitted application workloads; never expose Docker, PostgreSQL, worker or admin control ports.
- [ ] Verify domain ownership before creating DNS records.
- [ ] Automate TLS issuance/renewal and test certificate rotation.
- [ ] Apply request/body/connection limits, rate limiting, abuse controls and DDoS protections.
- [ ] Test tenant-to-tenant routing isolation and default-deny behavior.
- [ ] Publish status and incident-response contacts.

### Gate 5 — production acceptance
- [ ] Complete external security review and restore/recovery exercise.
- [ ] Verify all launch gates against a named release commit.
- [ ] Obtain explicit approval from the infrastructure account owner.
- [ ] Publish the public endpoint only after all preceding gates pass.

## Current decision

Until the identity, tenant isolation, isolated builder, scheduler, registry, and gateway gates pass, keep MAL GALAXY private. The current repository provides a control-plane development foundation and host bootstrap assets; it is not yet a public application-hosting service.
