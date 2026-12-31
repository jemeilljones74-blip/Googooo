# MAL GALAXY DNA — Release Provenance v1

MAL GALAXY DNA is an independent provenance and integrity component. It borrows the general verifiable-manifest pattern from the user's Project DNA work, but uses its own schema, code, signing identity and release lifecycle. It does not import LUMEN code or alter LUMEN data.

## What it records
- MAL GALAXY application identity.
- Source repository and exact source commit.
- Runtime and builder identity.
- OCI artifact name, SHA-256 digest and byte size.
- Canonical artifact-set digest.
- Ed25519 signature, signing-key identifier and signed-body digest.

## Platform contribution
1. Build workers create an unsigned release manifest after producing an image.
2. A trusted signing service signs the manifest using a private key held outside source control.
3. The registry stores the image by immutable digest alongside the signed manifest.
4. Deployment admission verifies the signature, trusted key ID, source commit and artifact digest before rollout.
5. Runtime events reference the release-manifest digest for audit and rollback traceability.

## Security requirements
- Never commit private signing keys or place them in image layers, manifests, logs or backups.
- Use a secret manager/KMS-backed signing service for production; local test keys are ephemeral only.
- Keep public verification keys in trusted deployment configuration and define a key-rotation/revocation process.
- A valid signature proves integrity and signer identity relative to a trusted key; it does not prove source code is safe or that a build is secure.
- Do not deploy untrusted artifacts merely because their manifest verifies. Build isolation, source review, vulnerability scanning, policy checks and runtime isolation remain separate gates.

## Current implementation boundary
The manifest, canonicalization, hashing, Ed25519 signing/verification library and unit tests are implemented. The control-plane API, build worker and registry are not yet integrated with this library. No production signing key is generated or provisioned.


## Control-plane integration (release 0.4 development)
The admin-authenticated endpoint `POST /api/dna/verify` now accepts a signed manifest and verifies it against `MAL_GALAXY_DNA_PUBLIC_KEY`. It returns the verified source and artifact descriptors, rejects tampered/untrusted manifests with HTTP 422, and returns HTTP 503 when no trusted key is configured. This is a verification endpoint only: it does not yet authorize a deployment or prove that the builder was isolated.

Configure the trusted public key as a base64-encoded 32-byte Ed25519 public key in the control-plane environment. Keep the corresponding private key in a KMS/secret manager used only by a trusted signing service. Never configure the private key in the public API container or commit it to Git.


## DNA Cybersecurity baseline (release 0.4 development)

The control plane now applies browser-facing security response headers:
- `X-Content-Type-Options: nosniff` and `X-Frame-Options: DENY`.
- A restrictive Content Security Policy that blocks plugins and framing and limits resource origins to the platform itself. Inline script/style allowances remain temporarily because the existing dashboard embeds its UI; remove these allowances when the dashboard assets are externalized.
- `Referrer-Policy: no-referrer` and a restrictive Permissions Policy.
- `Cache-Control: no-store` for API and internal worker responses to reduce sensitive response caching.
- In production mode (`MAL_GALAXY_ENV=production`), interactive API documentation endpoints are disabled. HSTS is emitted on HTTPS responses.

These are baseline browser protections, not a complete cybersecurity system. They do not replace identity management, MFA, per-user and per-organization RBAC, tenant isolation, rate limiting, WAF/DDoS protection, secret management, database encryption, dependency/image scanning, isolated builds, runtime sandboxing, backups, monitoring or incident response.

## Required DNA security architecture

1. **Identity and access:** individual accounts, MFA, short-lived sessions/tokens, organization roles, least privilege, and separate service identities for control plane, workers and runtime.
2. **Application and tenant isolation:** enforce organization ownership on every application, deployment, log, secret and storage query; test cross-tenant denial.
3. **Secrets:** use a managed secret store/KMS; never return secrets to browsers or write them into logs, images, manifests or source control. Rotate and revoke credentials.
4. **Supply chain:** isolated ephemeral builds, pinned dependencies/base images, SBOM generation, vulnerability and malware scanning, policy checks, signed provenance, private registry and digest-only deployment.
5. **Runtime:** non-root workloads, read-only filesystems where practical, dropped Linux capabilities, seccomp, resource quotas, network policies, TLS ingress and controlled egress.
6. **Detection and recovery:** tamper-evident security audit events, centralized logs/metrics/alerts, immutable backups, restore drills, incident playbooks and key revocation.
7. **Secure development:** dependency pinning, static analysis, secret scanning, code review, automated security tests and protected release branches.

## Honest operational status

Implemented in source: Ed25519 release provenance verification/admission and persistence; browser security response headers; API no-store policy; production-mode docs disabling; tests authored for the new header/cache behavior.

Not yet verified or deployed: a fresh CI run for these changes, production HTTPS/HSTS behavior behind the actual ingress, identity/MFA/RBAC, tenant boundaries, WAF/rate limiting, KMS, private registry, scanner, runtime sandbox, monitoring and incident-response controls. Do not treat the platform as production-secure until these gates are implemented, independently tested and deployed.


## Production service-credential hardening

The control plane now fails closed in production if the admin or worker service credential is missing, shorter than 32 characters, or shared between the two service identities. Credential comparison uses constant-time `hmac.compare_digest`. Development/test mode retains short test credentials so local automated tests remain practical.

This is an interim service-to-service authentication safeguard, not a replacement for individual user identity, MFA, scoped OAuth/OIDC service identities, credential rotation, or a managed secrets vault. Production credentials must be generated independently with a cryptographically secure random generator and injected through a secret manager; do not commit them or paste them into source code.
