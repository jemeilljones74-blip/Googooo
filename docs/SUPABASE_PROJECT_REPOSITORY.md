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
This is a tested backend component, not a live hosted service. The Streamlit UI still uses the local SQLite workspace. No live Supabase project, user accounts, session lifecycle, database migration execution, or customer data migration has been configured. Do not advertise hosted account isolation as live until the migration is applied and the two-user RLS acceptance suite passes against the actual project.

## Usage contract
Construct the store only on a trusted server after receiving a user access token through a supported session boundary. Never accept the token from an arbitrary project form field, log it, store it in Git, or place it in a URL. Keep refresh-token handling in the authentication/session layer, not in the project repository.
