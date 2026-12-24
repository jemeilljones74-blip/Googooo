# Supabase Tenant Foundation — Deployment and Acceptance

## Migration
Apply `supabase/migrations/202612240001_tenant_foundation.sql` to a dedicated Supabase project using the Supabase migration workflow. Review the SQL and project configuration before applying. It creates user-owned profiles, projects, project events, RLS policies, and a private Storage bucket.

Object keys must begin with the authenticated user's UUID, for example:
`<auth.uid()>/projects/<project-uuid>/source/<random-object-id>`.
Never use an original filename as the object key. Keep buckets private and issue signed URLs only after authorization.

## Critical constraints
- The Supabase service-role key bypasses RLS. It must never be sent to browsers or included in the Streamlit client bundle. If a trusted backend uses it, that backend must independently enforce tenant ownership on every operation.
- Use the publishable/anon key only with a verified user session and RLS. A publishable key is not a secret and does not grant a user identity.
- The current `workspace.py` and Streamlit project UI still use a local SQLite registry without an account owner column. They are development-only and are not protected by this migration.
- Do not switch the app to this database until project CRUD is migrated to Supabase and authenticated user context is propagated to every query.
- This migration does not create login UI, server sessions, file scanning, malware quarantine, billing, or paid entitlements.
- Supabase Storage policies enforce the first folder segment as the user's auth UUID. The application must generate this path itself from the verified session; do not accept a caller-supplied owner folder.
- Validate that RLS applies to all tables, and test using two separate authenticated test users before customer data is accepted.

## Acceptance tests before production
1. User A can create, read, update, and delete their own project.
2. User B cannot select, update, delete, or add events to A's project, even when A's UUID is known.
3. An anonymous client cannot read or write profile, project, or project-event records.
4. User A cannot list, download, overwrite, or delete objects stored under User B's UUID folder.
5. User A cannot upload to a different user's UUID folder.
6. Direct REST requests, not just the application UI, enforce every policy.
7. Storage bucket remains private; unauthenticated object URL access fails.
8. Service-role credentials are absent from source, client configuration, logs, and browser bundles.

Record the Supabase project identifier (not secrets), migration version, test identities in synthetic form, test date, and results in the release record. Never place actual tokens or secrets in that record.
