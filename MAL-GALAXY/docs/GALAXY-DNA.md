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
