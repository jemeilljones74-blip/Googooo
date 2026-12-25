# LUMEN Project DNA v1

## Purpose

Project DNA gives each saved CAD revision a portable, verifiable identity. This is a foundation layer; it does not migrate existing project records or change the current storage backend.

## Manifest model

- Project identity: stable project ID and title.
- Revision identity: UUID, UTC creation time, and optional parent revision UUID.
- Artifact inventory: stable artifact ID, display name, media type, byte count, SHA-256 digest, and deterministic content-addressed object key.
- Artifact-set digest: SHA-256 over canonical JSON for the complete sorted artifact inventory.
- Signature: Ed25519 signature over canonical JSON for the complete unsigned manifest, with a key identifier and signed-body digest.

Canonical JSON sorts object keys, uses compact separators, encodes UTF-8, and rejects non-finite JSON numbers. Artifact descriptors are sorted by ID before their aggregate digest is computed.

## Persisted revision history

Both persistence adapters now create an immutable revision snapshot when a project is created and whenever an artifact is added. Each snapshot stores the canonical manifest, its SHA-256 digest, a revision UUID, and the parent revision UUID. The SQLite and PostgreSQL schemas add revision tables without rewriting existing project or artifact rows. Existing projects receive a baseline revision the next time the schema initializer runs. Owner-scoped history reads verify the stored manifest digest before returning it.

The backup exporter uses the latest persisted revision manifest before signing it. Revision history is additive and append-only through the current application API; a future edit/delete workflow must create a new revision and must not rewrite earlier snapshots.

## Signing-key operations

The application must keep the Ed25519 private key in the deployment secret manager. It must never be committed to Git, embedded in a backup, or logged. The public key is distributed to restore/verification clients as trusted configuration. The key identifier is the first 24 hexadecimal characters of SHA-256 over the raw public key.

The production service uses Railway variables LUMENCAD_DNA_PRIVATE_KEY_B64 and LUMENCAD_DNA_PUBLIC_KEY_B64. The private value is write-only secret material; the public value is safe to distribute with verification clients. Both values have been staged for the production service and are not live until the code-and-secret deployment is committed. The module accepts base64-encoded raw Ed25519 key bytes:
- private key: 32 bytes before base64 encoding;
- public key: 32 bytes before base64 encoding.

Key generation and deployment-secret provisioning are a separate operational step. Do not enable signed-backup claims until the production private key and trusted public key have been provisioned and a production round-trip verification has passed.

## Content-addressed object layout

The content_object_key function returns a deterministic key in the form sha256/<first-two-hex>/<full-sha256>. This is a target layout for a future storage migration. Existing UUID-named blobs remain untouched until a separately tested migration and rollback plan exists.

## Compatibility and rollout

This library is additive. Existing SQLite/PostgreSQL schemas, project IDs, artifact IDs, local blobs, S3 objects, OAuth settings, and current backup format remain unchanged. New revisions should be introduced through a later storage-adapter integration after database migration and recovery tests are in place.

## Acceptance tests

Automated tests cover canonical serialization, deterministic content keys, revision metadata, Ed25519 sign/verify, manifest tampering, untrusted signing keys, and duplicate artifact rejection.
