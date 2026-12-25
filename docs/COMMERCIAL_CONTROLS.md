# LUMEN CAD — Commercial, Ownership, Delivery and Reporting Controls

**Scope:** Product catalog and offer definitions; non-financial order/project records; project ownership; artifact integrity and download audit; reporting definitions; automated regression coverage.

**Boundary:** This work defines product metadata and software controls. It does not implement checkout, collect payment credentials, create merchant accounts, grant paid entitlements, or activate a payment provider. No prices, tax rates, payment statuses, or revenue amounts are invented.

## 1. Product catalog and offers

The four initial offer definitions remain:

| Catalog key | Offer | Intended value | Commercial state |
|---|---|---|---|
| `explorer` | Explorer | Limited evaluation workflow and preview | Free offer definition |
| `project_package` | Project Engineering Package | A reviewed, identified project deliverable and its provenance files | One-time offer definition; not purchasable |
| `studio_monthly` | Studio | Professional capacity and advanced workflows only as shipped | Subscription offer definition; not purchasable |
| `enterprise_contract` | Enterprise | Contract-defined seats, capabilities, and support only when staffed | Sales-led offer definition; not purchasable |

Each catalog version must state: stable key, version, public name, description, audience, included capabilities, exclusions, feature/usage limits, availability, support boundary, and owner approval. Monetary fields remain unset until commercial terms are approved outside this code change. A feature must not be advertised as included until it is present and tested in the deployed application.

## 2. Order and project records

A project remains the durable technical workspace. A commercial request/order record is a separate reference to a project and a requested deliverable; it is not a payment record.

Required non-financial order/request fields:

- opaque request ID;
- authenticated owner identity key (issuer + subject-derived key);
- project ID and requested artifact/deliverable identifiers;
- catalog offer key and catalog version requested;
- request status: `draft`, `submitted`, `accepted`, `in_progress`, `delivered`, `cancelled`;
- created/updated timestamps and status-change history;
- scope summary and delivery notes;
- actor and audit correlation ID for each transition.

Do not place card data, bank data, payment credentials, price, tax, settlement, or paid-entitlement claims in this record. Any future financial ledger is a separately governed system and is outside this implementation scope. A request does not imply acceptance, delivery, payment, or revenue.

## 3. Secure project ownership controls

The existing storage boundary uses a stable owner key derived from the verified OIDC issuer and subject, not email or browser-supplied identity. Every project and artifact operation must retain this boundary:

1. derive identity only from validated OIDC claims;
2. scope list/read/write operations to the issuer+subject owner key;
3. verify artifact-to-project association before returning bytes;
4. reject cross-owner project and artifact access without revealing whether another owner's identifier exists;
5. validate artifact display names and keep storage paths private;
6. verify byte length and SHA-256 on every artifact read;
7. preserve revision manifests and verify their stored digest.

Email is display/contact metadata only; it is not an ownership key. A project ID or artifact ID is an identifier, not an authorization token.

## 4. Download integrity and audit records

The current application provides Streamlit download controls after owner-scoped reads. Storage verifies the artifact's byte length and SHA-256 before returning bytes. The audit module provides append-only JSONL records linked by HMAC; its key must be supplied externally and must not be committed to source control.

A download audit event should contain only metadata: event type, actor owner key, project ID, artifact ID, artifact SHA-256, byte count, timestamp, outcome, and correlation ID. Never log artifact bytes, access tokens, passwords, or secrets. The HMAC chain is tamper-evident, not immutable; production audit retention should copy events to separately administered append-only storage.

**Implemented in this change:** saved-project artifact downloads, complete saved-project backup downloads, generated baseline outputs, repair reports, reviewed SVG/SCAD/STL/manifest outputs, generated project ZIPs, inferred mesh downloads, and recovery audit report downloads invoke an HMAC audit callback with actor, project/artifact identifiers, SHA-256, byte count, and outcome metadata. The callback records a visible warning when the external HMAC key is missing or too short.

**Remaining production gap:** the default JSONL audit path is local (`.lumencad-data/audit.jsonl`) unless explicitly overridden. The owner must configure a persistent protected path or ship events to separately administered append-only storage, provision the 32+ byte HMAC key in Railway secrets, and verify retention/restore. Callback coverage is implemented in source, but end-to-end execution and production retention are not yet validated.

## 5. Revenue and commercial reporting specifications

Revenue reporting must be based on authoritative, reconciled records, not offer definitions, requests, clicks, or application state. Each future report must identify currency, timezone, period, cohort basis, source, data freshness, and reconciliation state.

Keep these concepts separate:

- offer views and catalog availability (product analytics);
- submitted/accepted/delivered requests (operational activity);
- successful captured funds, completed refunds, disputes, processor fees, and payouts (provider financial records);
- accounting revenue (recognition policy maintained with the business accountant);
- MRR and ARR (subscription run-rate metrics, never cash-received labels).

No provider ledger is connected in this scope. Therefore financial totals must be reported as **not available / not reconciled**, not inferred from orders or projects. Do not represent a missing data source as zero.

## 6. Automated non-payment regression suite

The suite must run without payment-provider credentials, network calls, or live/test checkout. It protects:

- OIDC issuer/subject identity validation and expiration handling;
- owner isolation when either issuer or subject differs;
- project and artifact cross-owner denial;
- artifact size/hash verification and path/name validation;
- immutable revision-chain access and manifest digest checks;
- audit HMAC chain verification and tamper detection;
- separation between catalog/request metadata and financial claims;
- explicit disabled state for paid checkout until a separately approved implementation exists.

Existing tests already cover basic project persistence, cross-identity denial, path traversal rejection, artifact hash checking, revision linkage, revision tampering, and audit HMAC verification. Added tests in this change expand issuer/subject separation and principal validation. They do not establish that download events are wired into the UI.

## 7. Release acceptance

- All existing and added non-payment tests pass in CI.
- Cross-owner negative tests pass for projects, artifacts, and revisions.
- Tampered artifact bytes and revision manifests are rejected.
- Audit log integrity tests pass with an externally supplied test key.
- No secrets or provider credentials appear in repository files.
- Paid checkout remains visibly disabled; no paid entitlement can be created by a browser redirect or local flag.
- Download-event instrumentation remains an explicit follow-up until the app paths and audit records are connected end-to-end.
- Production release is not claimed until CI and deployment evidence are green.
