# LUMEN CAD — Production readiness register

This register distinguishes repository implementation from external configuration and release approval. A successful CI run is not a hosted production deployment.

## Implemented in branch `lumen-cad/oidc-authentication`
- OIDC sign-in through Streamlit's maintained authentication flow.
- Principal identity uses issuer and subject claims; explicit token expiry and optional not-before checks fail closed.
- Owner-scoped project metadata in SQLite.
- Private local artifact blobs with opaque filenames, path-safe display names, SHA-256 integrity verification, and per-read owner checks.
- Generated CAD outputs are saved under the authenticated owner and can be listed/downloaded after sign-in.
- Automated tests cover OIDC claim validation, persistence across store instances, cross-owner access denial, path traversal rejection, and artifact tamper detection.

## Production gates

| Gate | Current state | Required evidence before release |
|---|---|---|
| Identity | Code implemented; provider not configured | Real OIDC client, exact callback URL, MFA policy, encrypted secrets, account recovery/deactivation test |
| Tenant isolation | Owner checks implemented in local store | Independent security review; adversarial cross-tenant tests across every route and artifact path |
| Persistence | SQLite + filesystem backend implemented | Private persistent encrypted volume or managed DB/object store; multi-instance strategy; capacity and concurrency tests |
| Data protection | Local path permissions and SHA-256 integrity checks | Managed encryption keys, encryption at rest/in transit, backup encryption, retention/deletion/export, tested restore |
| Audit/operations | Existing hash-linked audit helper | External append-only retention, monitoring, alerting, rate limits, incident process, dependency/image scanning |
| Deployment | Container build/health check exists in CI | Actual hosted environment, HTTPS, secret injection, persistent mount, health/rollback and restore evidence |
| Commercial | No billing or entitlement enforcement | Provider account and approved product/price/tax/refund terms; verified webhook signatures; idempotent subscription state; server-side entitlement tests |
| Release approval | Not approved | Latest-commit CI success, independent security review, production smoke test, owner release authorization |

## Storage deployment configuration

Set `LUMENCAD_DATA_DIR` to a private, persistent mounted directory. If unset, the app uses `.lumencad-data`, which may be ephemeral on a hosted service. The local SQLite/filesystem implementation is for development or a single-instance persistent-volume deployment; it is not a managed encrypted object store and must not be described as such.

Do not place real identity-provider credentials, database passwords, storage keys, payment secrets, or recovery codes in Git or issues. Supply them only through the selected provider's encrypted secret manager.

## CI verification boundary

- Commit `c240821` passed unit tests, image-to-STL integration, and Docker image build, but its container health smoke test failed.
- Root cause: the smoke test mapped host/container port 8501 but did not set the container's `PORT`; the image correctly defaulted to 8080, so the test probed the wrong port.
- Commit `3deac55` corrects the test by setting `PORT=8501`, matching the port mapping, and guarantees container cleanup.
- Workflow run [51682902252](https://github.com/jemeilljones74-blip/Googooo/actions/runs/51682902252) is queued for the corrected commit. Do not merge until that run completes successfully.

## Release rule

Do not enable confidential multi-customer use or paid downloads until all applicable gates have objective evidence. Missing provider accounts, secrets, storage services, domain/callback configuration, and billing configuration are external prerequisites—not values to fabricate in source code.
