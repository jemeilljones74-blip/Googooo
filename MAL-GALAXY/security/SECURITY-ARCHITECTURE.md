# MAL GALAXY Security Architecture

Status: engineering baseline; not a production security certification.
Owner: MANSA AURUM LUMEN VENTURES, INC.
Scope: MAL GALAXY only. LUMEN remains a separate product and security boundary.

## Security objectives

1. Protect platform control-plane authority and customer workloads from each other.
2. Treat every submitted repository, build script, dependency, image, and runtime workload as untrusted.
3. Make release identity verifiable from source revision through immutable image digest and deployment.
4. Minimize credential lifetime, authority, exposure, and blast radius.
5. Preserve evidence for administrative, build, release, and runtime security events.
6. Make recovery possible without making the DNA signing key or a single administrator a universal point of failure.

## Current verified implementation boundary

The repository currently contains:
- Separate admin and worker service-token checks; production mode rejects credentials shorter than 32 characters and rejects reuse of the same admin and worker secret. Regression coverage now explicitly rejects using the admin credential on worker endpoints and the worker credential on admin endpoints.
- Ed25519-signed GALAXY DNA release manifests, SHA-256 artifact digests, trusted-public-key verification, and deployment admission checks binding application, repository, requested commit, runtime, and exact image digest.
- Persisted release attestations and deployment event records.
- Baseline browser response headers and production disabling of interactive API documentation. Each HTTP request receives a server-generated correlation ID returned as `X-Request-ID`; privileged audit-event metadata records the same ID without logging authorization headers or request bodies.
- A documented secure worker contract.

These controls are code-level foundations. They do not establish that a production host, worker, registry, identity provider, key-management service, or monitoring system exists or is configured. CI and production runtime status must be verified independently.

## Required trust boundaries

### 1. Identity and control plane
- Replace shared human-admin tokens with an OIDC identity provider and individual accounts.
- Require phishing-resistant MFA (WebAuthn/passkeys) for privileged users.
- Enforce server-side role and resource authorization on every operation.
- Use organization and project membership checks; never rely on UI hiding as authorization.
- Separate read-only, application-operator, organization-admin, security-admin, and platform-owner capabilities.
- Require step-up authentication and explicit confirmation for destructive or security-sensitive operations.
- Keep worker identity separate from every human identity.

### 2. Tenant isolation
- Every application, deployment, secret, log, artifact, and runtime resource must have an immutable tenant/project owner.
- Derive tenant scope from authenticated server-side identity, never from an untrusted request field.
- Add database-level constraints and tests for cross-tenant reads, writes, IDs, events, logs, and artifact access.
- Use per-tenant namespaces, service accounts, network policy, quotas, and storage boundaries.
- Deny cross-tenant access by default; test IDOR/BOLA cases on every resource API.

### 3. Build execution
- Never execute customer build code in the control-plane process or on a shared privileged host.
- Use a disposable rootless/daemonless sandbox per job, with user namespaces, seccomp and mandatory access controls.
- Do not mount a host container socket or host credentials into a build.
- Apply CPU, memory, process, disk, wall-clock, and output limits.
- Disable outbound network by default; permit only explicit, logged dependency mirrors where feasible.
- Use short-lived, job-scoped checkout credentials; do not expose platform or tenant runtime secrets to build steps.
- Destroy workspace, credentials, caches containing secrets, and sandbox after completion or cancellation.
- Scan dependencies, source, image, and SBOM; enforce policy before image publication.

### 4. Release DNA and signing
- Keep the signing private key outside the control plane and outside build workers, preferably in managed KMS/HSM.
- Give the signer a narrow authenticated interface; it must independently validate build identity and policy results.
- Use key IDs, rotation, revocation, and overlapping trust during planned rotation.
- Bind attestations to source repository, immutable commit, builder identity, build parameters, SBOM, scan results, runtime, and exact OCI digest.
- Verify provenance again at deployment and runtime admission.
- Keep an offline recovery trust root and documented revocation procedure.
- DNA is evidence and policy enforcement, not a substitute for identity, isolation, backups, or independent oversight.

### 5. Secrets and network
- Store secrets in a managed secret manager; never in source, images, build logs, browser storage, or database plaintext.
- Issue short-lived workload identity credentials; rotate and revoke automatically.
- Use TLS for all service links, private networking for control-plane and data services, and default-deny ingress/egress.
- Apply per-identity, per-tenant, and per-route rate limits at a shared gateway; in-process counters are not a production substitute.
- Add CSRF protection for cookie-authenticated browser operations and strict CORS allowlists.
- Remove inline script allowances from CSP after dashboard scripts/styles are externalized and nonce/hash policy is tested.

### 6. Audit, detection, and response
- Record actor/workload identity, tenant, action, target, decision, timestamp, request correlation ID, and relevant immutable artifact IDs.
- Never log credentials, authorization headers, secret values, or sensitive customer payloads.
- Export security events to a separately permissioned, tamper-evident external sink.
- Alert on repeated authentication failures, privilege changes, unusual token use, cross-tenant denials, signing-key events, policy bypass attempts, and anomalous deployment activity.
- Define incident severity, containment, credential revocation, evidence preservation, notification, and recovery runbooks.
- Test restore and incident exercises; a backup is not verified until restoration is demonstrated.

## Security acceptance gates before public production

- [ ] OIDC accounts, phishing-resistant MFA, role-based authorization, and tenant isolation implemented and adversarially tested.
- [ ] Shared service tokens replaced by workload identities with short lifetimes and rotation.
- [ ] Central rate limiting, CSRF/CORS controls, and production CSP without unsafe-inline.
- [ ] Isolated ephemeral builder implemented and penetration-tested.
- [ ] Private OCI registry, SBOM, vulnerability scanning, policy gates, and independent signer connected.
- [ ] KMS/HSM key custody, rotation, revocation, and offline recovery tested.
- [ ] External tamper-evident audit sink, alerting, and incident response operational.
- [ ] Backups and point-in-time recovery tested from an isolated environment.
- [ ] Cross-tenant authorization tests and independent security review passed.
- [ ] Staging deployment, rollback, and production acceptance evidence recorded.

## Engineering order

1. Establish identity provider integration and server-side RBAC primitives.
2. Add tenant ownership to the data model and prove isolation with negative tests.
3. Add durable audit events and export to an independently permissioned sink.
4. Add gateway-level rate limiting and browser CSRF/CORS protections.
5. Implement isolated build workers and independent signing service.
6. Connect private registry, runtime admission, secrets manager, monitoring, and tested recovery.

Do not mark any gate complete based only on this document. Each gate requires code, automated tests, operational configuration, and recorded verification evidence.


## Implemented audit-ledger increment

The control plane now writes structured security-audit records for privileged application creation, application deletion, deployment queueing, and deployment cancellation. Records include the service-token actor label, action, resource type/ID, bounded metadata, timestamp, and a SHA-256 event digest. Regression coverage checks the expected events and digest format.

Limitations: the actor is a shared service-token identity, not an individual human. The digest is not a tamper-proof chain or independent immutable storage; a database administrator could rewrite records and recompute hashes. Production acceptance still requires per-user/workload identities, external append-only/WORM or independently permissioned audit export, integrity anchoring, access monitoring, and retention controls. Do not describe this ledger as immutable.
