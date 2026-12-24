# Google Cloud Run deployment runbook

This document prepares the repository for Cloud Run. It does not create Google Cloud resources or authorize billing.

## Container contract

Cloud Run injects the listening port in `PORT` (normally 8080). The repository Dockerfile now reads that variable and uses 8080 for local Docker by default. The health check uses the same port. The image build context excludes Git metadata, local environment files, Streamlit credentials, and the local project-data directory.

## Required external setup

1. Select the correct Google Cloud project and confirm its project ID.
2. Have the authorized billing administrator complete any required billing enrollment and approve the expected charges.
3. Enable Cloud Run, Cloud Build, Artifact Registry, Secret Manager, Cloud SQL Admin, and Cloud Storage APIs only after reviewing the applicable charges and permissions.
4. Create a dedicated runtime service account with least-privilege access. Do not use a personal owner account as the runtime identity.
5. Register a production OIDC web client. Add the exact Cloud Run HTTPS callback URL ending in `/oauth2callback`; keep a separate client for development.
6. Store the OIDC client ID, client secret, Streamlit cookie secret, and audit HMAC key in Secret Manager. Use random high-entropy secrets; never put secret values in Git, build arguments, Docker layers, or logs.
7. Provision a private Cloud Storage bucket with public access prevention, uniform bucket-level access, an explicit retention/lifecycle policy, and an approved encryption-key policy.
8. Provision Cloud SQL for PostgreSQL with private connectivity, automated backups, point-in-time recovery, and a tested restore procedure.
9. Configure HTTPS domain mapping through a production-supported load-balancer/DNS architecture. Verify domain ownership and DNS before directing users to it.

## Deployment commands (run by an authorized project administrator)

Replace placeholders locally; do not commit a populated copy of this file.

```bash
PROJECT_ID="YOUR_PROJECT_ID"
REGION="YOUR_REGION"
SERVICE="lumencad"
REPOSITORY="lumencad"
IMAGE="$REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$SERVICE:RELEASE_TAG"

gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com secretmanager.googleapis.com \
  sqladmin.googleapis.com storage.googleapis.com

gcloud artifacts repositories create "$REPOSITORY" \
  --repository-format=docker --location="$REGION"

gcloud builds submit --tag "$IMAGE" .

gcloud run deploy "$SERVICE" \
  --image "$IMAGE" --region "$REGION" \
  --port 8080 --no-allow-unauthenticated \
  --service-account "YOUR_RUNTIME_SERVICE_ACCOUNT" \
  --set-secrets "STREAMLIT_AUTH_CLIENT_SECRET=YOUR_SECRET_NAME:VERSION" \
  --set-secrets "STREAMLIT_COOKIE_SECRET=YOUR_COOKIE_SECRET_NAME:VERSION"
```

The command above is a deployment skeleton, not a complete deployment. The Streamlit OIDC configuration must be supplied in the exact format supported by the chosen deployment configuration; secret environment variables alone do not automatically populate `.streamlit/secrets.toml`. Prefer generating the configuration at container startup from mounted Secret Manager values, or use the platform's supported secret-file mount. Never echo secret values.

## Critical data-persistence blocker

The current `ProjectStore` uses SQLite and local filesystem blobs. Cloud Run's writable container filesystem is ephemeral and instance-local. Do not deploy this implementation as a multi-user production service expecting durable projects.

Before production traffic, replace `ProjectStore` with a PostgreSQL metadata backend and private Cloud Storage artifact backend. Preserve the existing owner-key rule based on verified OIDC `iss` + `sub`, enforce owner authorization in every query and object operation, and use non-public object names. Add migration tests, cross-tenant denial tests, signed/authorized download tests, concurrency tests, and restore tests. Cloud Storage FUSE is not a drop-in replacement for SQLite's database filesystem semantics.

## Release gates

- Latest branch CI succeeds.
- The production OIDC client, callback, MFA and account lifecycle policy are tested.
- Runtime service account has only required permissions.
- Database and bucket are private; encryption and managed-key controls are verified.
- Backup restore is demonstrated, not merely enabled.
- Upload size/type limits, quotas, rate limits, monitoring, audit export, and retention/deletion are tested.
- A production HTTPS smoke test confirms sign-in, create project, save artifact, sign out/in, owner-only download, and cross-account denial.
- Billing/subscription entitlements remain disabled until payment provider onboarding, signed webhook verification, idempotency, refunds/cancellation, and server-side entitlement tests are complete.

Do not merge or advertise the application as commercially production-ready until these gates have evidence.
