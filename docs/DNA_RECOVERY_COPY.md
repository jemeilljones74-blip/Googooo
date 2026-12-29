# DNA Recovery Copy

DNA Recovery Copy verifies the Ed25519 signature on a trusted Project DNA
manifest, verifies every source artifact's exact size and SHA-256 digest,
then stages byte-for-byte copies in a new isolated quarantine directory.

## Safety model

- The trusted public key must come from an independently controlled trust store.
- The signed manifest, not a mutable local hash list, is the source of truth.
- Source and quarantine roots must be separate.
- Every source path is constrained beneath the source root.
- Symlinks, traversal paths, missing files, size mismatches and hash mismatches
  are rejected.
- Any failure removes the incomplete staging directory.
- The source is never modified; production promotion is never performed.
- Every staged copy is marked STAGED_FOR_REVIEW and requires a separate,
  human-approved restore procedure.

## Usage

Call `prepare_recovery_copy` with a signed manifest, trusted public key,
source root, separate quarantine root, and artifact-ID-to-relative-path map.
Keep the returned report with the incident record. Do not treat staging as
proof that the application or CAD model is functionally correct; run the
relevant integrity, geometry, application and launch checks after review.
