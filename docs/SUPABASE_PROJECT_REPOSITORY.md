# User-scoped project repository

`src/lumencad/project_store.py` adds a backend repository for project creation, account-scoped listing, and optimistic-revision updates.

## Security properties
- `UserProjectStore.from_access_token()` first calls the remote Supabase Auth verification adapter.
- The owner ID comes only from the verified provider subject. Callers cannot supply an owner ID to create/list/update operations.
- The PostgREST client is scoped with the verified bearer token; database RLS remains mandatory.
- Queries also include an explicit owner filter as defense in depth.
- Updates require the expected revision and increment it, preventing silent stale overwrites.
- The module uses the publishable/anon key only. Never substitute the service-role key.

## Current integration status
This repository is now wired into the Streamlit app: sign-in, sign-up, verified access-token use, refresh-token renewal, sign-out, and tenant-scoped project CRUD/history use the Supabase project store. The old local SQLite workspace is no longer used by the customer app path. This is application-code integration only: no live Supabase project credentials have been supplied, the SQL migration has not been applied, and no two-user RLS acceptance suite has run against a live project. Hosted customer access must remain disabled until those external deployment steps and tests are complete.

## Usage contract
Construct the store only on a trusted server after receiving a user access token through a supported session boundary. Never accept the token from an arbitrary project form field, log it, store it in Git, or place it in a URL. Keep refresh-token handling in the authentication/session layer, not in the project repository.
