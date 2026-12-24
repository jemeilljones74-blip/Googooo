# LUMEN CAD — Authentication, Private Storage, and Payment Verification Specification

**Status:** implementation specification; production integration not yet active  
**Applies to:** customer accounts, projects, uploads, generated CAD artifacts, subscriptions, paid exports, and metered compute  
**Security posture:** deny by default; no customer data or paid access based on browser-supplied claims

## 1. Release boundary

This specification authorizes engineering work toward real account authentication, private durable storage, and server-verified payment state. It does not itself create a provider account, configure secrets, deploy infrastructure, accept money, or establish legal authority to operate a payment account. Keep checkout, subscription activation, and paid production jobs disabled until the launch gates in section 8 are met and an eligible adult/business operator has completed provider onboarding and required review.

The repository has previously been identified as public. Do not put customer records, private design files, credentials, production configuration, database snapshots, or real webhook payloads in this repository or its issue/PR history. Move the production source to a private repository before confidential customer work begins; review existing history and rotate any credential ever committed.

## 2. Account authentication

### Provider boundary
- Use a managed OpenID Connect (OIDC) identity provider; do not build password storage or authentication cryptography in LUMEN CAD.
- Configure Authorization Code flow with PKCE, exact redirect URI allowlists, issuer and audience validation, state and nonce validation, and short-lived access tokens.
- Support verified email and passkeys where available. Require MFA for staff/admin accounts and privileged support actions.
- Do not permit public self-selection of staff/admin roles. Staff access is provisioned separately and audited.
- Store only the provider's stable subject identifier (issuer + subject) as the external identity key. Email is a contact attribute, not the tenant primary key.
- Never accept account_id, role, plan, subscription status, or entitlement from a query string, form field, local storage, or client-side session state.

### Application session
- Exchange a validated identity assertion server-side, then issue an opaque session identifier in a cookie with Secure, HttpOnly, and SameSite=Lax (or stricter where compatible), narrow domain/path scope, and rotation after login/privilege change.
- Enforce CSRF protection on state-changing browser requests. Validate Origin/Referer as a supplementary control, not the only control.
- Use idle and absolute session expiry; revoke sessions on logout, account disablement, credential reset, or suspected compromise.
- Do not put bearer tokens or provider refresh tokens in browser local storage. Keep provider secrets and refresh tokens server-side in a managed secret store.
- Re-check authorization on every API request, background-job enqueue, artifact download, and administrative operation.

### Identity-to-tenant mapping
Create a server-owned mapping table with a unique (issuer, subject) pair and an internal random UUID account_id. The server derives account_id from the validated session. Every project, job, usage event, subscription mapping, upload, and artifact carries that internal account ID. Never accept it as an authority-bearing client parameter.

## 3. Private data and artifact storage

### Data services
- Replace local SQLite as the production system of record with managed PostgreSQL in a private network. Use TLS in transit, encrypted storage, automated point-in-time recovery, and separate least-privilege database roles for migrations, application reads/writes, and reporting.
- Enforce tenant isolation in the service layer and PostgreSQL Row-Level Security (RLS). Set tenant context transaction-locally from the verified server identity; do not let a caller choose the RLS account context. Test that missing tenant context returns no rows.
- Store uploaded source images and generated CAD files in a private object-storage bucket/container with public access blocked. Use server-generated random object keys; original filenames are display metadata only and never storage paths.
- Issue short-lived, single-purpose signed download URLs only after server-side ownership and entitlement checks. Do not expose permanent public object URLs.
- Encrypt sensitive fields and objects with managed KMS keys; separate production and non-production keys. Rotate keys and document recovery procedures.

### Upload and processing pipeline
1. Authenticate and authorize the request; enforce per-file and per-account size/rate limits.
2. Stream to a quarantine prefix, not directly to a public or downloadable location.
3. Validate actual file signature/MIME, extension allowlist, dimensions, decompression limits, and parser resource limits. Normalize names and reject path traversal.
4. Scan with maintained malware/content scanning tooling. Treat scan errors/timeouts as quarantine, never as clean.
5. Parse/convert in an isolated worker/container with no ambient cloud credentials, restricted egress, CPU/memory/time limits, and read-only base filesystem.
6. Promote validated outputs to private tenant-scoped storage. Record SHA-256, source relationship, tool/version, timestamps, and audit event.
7. Delete quarantine material on a short documented retention schedule; apply account deletion and retention policies to source and derived files.

### Access, audit, and recovery
- Every object read/write/delete is authorized against the internal account ID and recorded in an append-only audit stream.
- Logs must not contain raw uploaded content, session cookies, access tokens, payment details, or full signed URLs. Redact identifiers where feasible.
- Backups are encrypted, access-restricted, and regularly restore-tested. Define RPO/RTO before launch.
- Provide export and deletion workflows with retention exceptions clearly disclosed. Legal retention requirements must be reviewed before enabling deletion promises.

## 4. Payment provider and verification model

### Provider integration
- Use hosted checkout/customer portal from a payment processor selected by the responsible business operator after eligibility, terms, fees, tax handling, refund policy, and jurisdictional review. LUMEN CAD must never collect or store card numbers, CVC, or bank credentials.
- The browser may request a checkout session for a server-selected product/price. The server derives customer/account association from the authenticated session and maps only approved price IDs to internal plan definitions.
- Return only the hosted checkout URL. A browser redirect, success page, client callback, or submitted receipt is never proof of payment.
- Keep provider secret keys in a managed secret store, restricted to the billing service. Use separate test/live credentials and never commit them.

### Verified webhook processing
- Receive provider events only over HTTPS. Verify the provider signature against the exact raw request body and endpoint-specific secret before parsing or trusting event data.
- Enforce the provider's timestamp tolerance and reject invalid, missing, stale, or malformed signatures.
- Persist each verified event ID in a durable webhook inbox with a unique constraint. A duplicate event is acknowledged without repeating side effects.
- Process asynchronously and idempotently. Validate provider account/mode, currency, amount, product/price ID, customer mapping, subscription ID, and expected account association before changing entitlements.
- Treat event delivery as unordered. Retrieve the current subscription/payment object from the provider API when needed; apply a monotonic state transition using provider object version/timestamps and a reconciliation job.
- Grant paid entitlement only after a verified successful payment/active subscription state is confirmed server-side. A checkout session created, redirect received, invoice drafted, or payment pending does not grant access.
- Revoke or suspend paid access on verified cancellation/expiry, unpaid invoice, chargeback, refund, or provider-reported delinquency according to a published grace-period policy. Do not infer cancellation from a missing webhook.
- Keep an auditable mapping of internal account, provider customer, subscription, price, invoice/payment reference, status, and lifecycle timestamps. Store no card data.
- Reconcile provider state against the internal subscription ledger on a schedule and alert on mismatches. Manual overrides require a privileged audited action with reason and expiry.

### Billing and usage fairness
- Charge only for server-confirmed completed premium jobs. Never meter failed, cancelled, or duplicate jobs.
- Require a unique idempotency key per job/charge operation and enforce uniqueness in durable storage.
- Disclose the price or usage unit before starting a billable operation. Preserve usage history and provide a clear support/refund path.
- Never trust units, job status, plan, or amount calculated only by the client. The server computes billable units from trusted job records.
- Keep free multi-view reconstruction and on-screen results free as currently specified; paid package downloads and Studio-only inference require server-side entitlement checks at the artifact/API boundary, not just a hidden UI control.

## 5. Authorization and data model

Minimum server-owned records:
- identities(issuer, subject, account_id, verified_at, disabled_at) with unique (issuer, subject).
- sessions(session_hash, account_id, expires_at, revoked_at, created_at); store only a hash of opaque session IDs.
- projects(id, account_id, ...), uploads(id, account_id, object_key, sha256, scan_status, ...).
- jobs(id, account_id, project_id, status, completed_at, ...).
- artifacts(id, account_id, project_id, job_id, object_key, artifact_type, sha256, ...).
- provider_customers(account_id, provider, provider_customer_id) with unique provider customer mapping.
- subscriptions(account_id, provider_subscription_id, provider_price_id, status, current_period_end, ...).
- webhook_inbox(provider_event_id, received_at, signature_verified_at, processed_at, processing_status, payload_digest) with unique provider event ID. Store only the minimum payload needed for audit/replay, encrypted and access-restricted.
- usage_events(account_id, job_id, usage_type, units, idempotency_key, status, completed_at) with uniqueness on the idempotency key and appropriate job/type key.

Every query and mutation must scope to the authenticated account. Cross-tenant access should return a non-disclosing not-found response. Background workers must receive a signed, short-lived job envelope with account/project/job IDs and revalidate ownership and job state against the database.

## 6. Required security tests

- Unauthenticated requests cannot read or mutate projects, jobs, uploads, artifacts, billing records, or usage.
- Account A cannot list, fetch, update, delete, download, or enqueue work against Account B's resources, including by guessing IDs.
- Client-forged account ID, role, plan, subscription status, price, units, job status, and artifact key have no effect.
- Missing tenant context fails closed at database/RLS and service boundaries.
- Expired/revoked sessions, invalid issuer/audience/nonce/state, CSRF attempts, and replayed authorization callbacks are rejected.
- Invalid webhook signature, wrong endpoint secret, stale timestamp, duplicate event, out-of-order event, wrong currency/amount/price/customer, and replayed payment event do not grant entitlement or duplicate billing.
- Pending, failed, refunded, disputed, cancelled, and expired provider states do not retain paid access beyond the explicitly approved policy.
- Signed URLs expire quickly and cannot be minted for another tenant's object.
- Upload scanner/parser failures remain quarantined; malicious, oversized, malformed, and decompression-bomb fixtures are rejected safely.
- Backup restore, key rotation, account deletion, audit integrity, rate limiting, and incident response are exercised before launch.

## 7. Recommended implementation sequence

1. Choose the identity provider and create development/test environments; configure OIDC, callback allowlists, MFA, and session lifecycle.
2. Add a server-side authentication middleware and identity-to-internal-account mapping. Remove any trust in client-provided account identifiers.
3. Provision managed PostgreSQL and private object storage with KMS, RLS, backup, and audit configuration.
4. Move project, upload, artifact, job, and usage access behind authenticated service/API boundaries. Keep Streamlit UI as a client, not the security boundary.
5. Add quarantine/scanning/isolated processing and signed-download authorization.
6. Select a payment processor with the responsible eligible business operator; implement hosted checkout in test mode only, signed webhook inbox, idempotent lifecycle processor, subscription reconciliation, and server-side entitlement resolution.
7. Complete security tests, independent review, restore drill, privacy/terms/refund/tax review, and operational readiness.
8. Only then request explicit launch approval to enable live checkout. Live keys and provider onboarding must be supplied/configured by the authorized operator through the provider's secure dashboard/secret manager, never pasted into chat or committed to Git.

## 8. Production launch gates — all required

- Private source repository and reviewed/rotated Git history; no secrets or customer data in public commits.
- Production OIDC provider configured and tested; MFA for privileged roles; revocation and recovery procedures.
- Managed PostgreSQL, tenant RLS, private object storage, KMS, backup/restore, and tested deletion/retention policy.
- Malware scanning and isolated processing; file limits and abuse/rate controls.
- Verified webhook signature handling, idempotency, reconciliation, refund/dispute/cancellation lifecycle, and no client-trusted entitlements.
- Complete authorization and cross-tenant test suite; independent security review and remediation of critical/high findings.
- Monitoring, alerting, incident response, support ownership, privacy notice, terms, pricing disclosures, and refund policy.
- Business/operator eligibility and payment-provider onboarding completed by the responsible adult/business representative.
- Separate explicit approval for live mode after test-mode evidence is reviewed.

**Until every gate is documented as passed:** no live checkout, no production customer uploads, no paid entitlement grants, and no claim that the application is production-secure or operational.
