# Production runtime guard

The current Streamlit application uses a local SQLite workspace and does not yet have a server-managed login/session boundary. It must not be exposed as a multi-customer production service.

## Runtime behavior
- Default `LUMENCAD_ENV` is `development` for local prototype work.
- When `LUMENCAD_ENV=production` or `prod`, the app stops before showing project operations, uploads, or processing controls.
- The guard is intentionally fail-closed. It is not a substitute for authentication or a production deployment.

## Before removing the guard
1. Complete OIDC authorization-code flow with PKCE and server-side session lifecycle.
2. Connect every project operation to the verified identity and internal tenant mapping.
3. Replace local SQLite as the production system of record.
4. Implement private object storage, quarantine scanning, isolated processing, and authorized signed downloads.
5. Enforce server-side plan entitlements and verified billing lifecycle; client-side buttons are not authorization.
6. Pass cross-account authorization tests against the live test environment.
7. Complete independent security review, backup/restore test, privacy/terms/support review, and deployment rollback rehearsal.

Do not set the production environment variable to imply readiness. Setting it currently disables customer-facing app access by design.
