# LUMEN CAD — Commercial Product Plan

## Product definition

**LUMEN CAD** is a browser-based engineering workspace for turning customer-supplied images and scan data into reviewable geometry candidates and traceable project packages.

The first paid product is deliberately narrower than the long-term LUMEN platform:

1. Create and manage a project.
2. Upload supported source images.
3. Extract visible 2D contours.
4. Review the source image and contour overlay.
5. Export SVG, OpenSCAD, a provenance manifest, and a complete source/output package.
6. Keep the source, assumptions, calibration inputs, and generated files distinguishable.

Multi-view reconstruction is included in the Free tier to encourage exploration and product adoption. Single-image 3D inference, team collaboration, priority processing, and advanced reports remain premium capabilities until their hosted runtimes, accuracy evidence, and customer workflows are validated.

## Initial customer and use case

Start with a narrow pilot audience that already works with reference images and needs a faster starting point for CAD profile work: independent CAD designers, prototyping studios, and small product-development teams.

The first offer is a **reviewable profile-conversion service/workspace**, not a promise that one photograph becomes a production-ready engineering drawing. Customer jobs must have a defined input format, expected output, review step, delivery time, and acceptance criteria.

## Customer journey

1. Public product page explains supported inputs, outputs, limitations, privacy posture, and pilot contact.
2. Customer requests access; an operator approves the account.
3. Customer creates a project and uploads permitted source material.
4. LUMEN processes the image and shows a contour overlay.
5. Customer reviews and adjusts settings; uncertain or inferred information remains labeled.
6. Customer downloads a versioned deliverable package.
7. Customer can request a human-reviewed refinement or a repeat conversion.

## Freemium packaging and pricing experiments

The product uses a free-to-start model. The free tier demonstrates the core value by allowing a user to create projects, process an image, and inspect the contour preview. Downloadable engineering deliverables are the first paid conversion point.

| Tier | Included capabilities | Commercial purpose |
|---|---|---|
| Free | Project organization, basic 2D profile processing, on-screen contour preview, multi-view 3D reconstruction | Low-friction product discovery, trust-building, and 3D product adoption |
| Project | Everything in Free plus SVG export, OpenSCAD export, provenance manifest, complete CAD package | Primary paid conversion: customers pay to take usable files and evidence out of the workspace |
| Studio | Everything in Project plus single-image AI 3D inference, team workspace, priority processing, and advanced reports | Premium tier for high-value inference and collaborative workflows |

**Recommended monetization focus:** keep basic processing, on-screen previews, and multi-view reconstruction free; make SVG/OpenSCAD/provenance and reconstruction-package downloads the main Project upgrade value; reserve single-image AI 3D inference and team/advanced workflows for Studio. This creates a clear reason to upgrade without making the free experience useless.

Specific dollar prices are not set yet. Treat price points as hypotheses to validate through interviews and pilot conversions. Do not publish a price, accept payment, or promise a service level until delivery cost, demand, support effort, refund/acceptance terms, and unit economics are known.

### Revenue from downloads and usage

- **Download revenue:** the Project upgrade unlocks exportable SVG/OpenSCAD files, provenance manifests, complete CAD packages, and downloadable multi-view reconstruction packages. Free users retain the ability to run multi-view reconstruction and inspect its results in the app.
- **Recurring revenue:** Studio is the subscription path for customers who need single-image 3D inference, team workflows, priority processing, and advanced reports.
- **Usage revenue:** after account authentication and reliable job metering are implemented, offer optional prepaid processing credits or clearly priced usage allowances for premium compute jobs. Keep the core multi-view reconstruction experience available in Free; do not silently meter or charge for it.
- **Fair billing rule:** meter only server-confirmed completed jobs, show the unit and estimated charge before a paid job starts, prevent duplicate charges on retries, provide a usage history, and define refunds for failed or materially incomplete jobs.
- **No premature collection:** these are product rules, not live billing. The current prototype has no authenticated customer accounts, usage ledger, or payment provider; it must not claim to charge or meter customers yet.

The current code has a server-defined entitlement matrix and the UI displays the tier distinction. It defaults every session to local FREE access because authenticated accounts and a trusted billing adapter are not connected. The upgrade control is intentionally disabled; a browser-side button must never grant itself paid access.

## Product boundary and claims

- A contour is extracted from visible image boundaries; it is not a semantic understanding of the entire object.
- A single image does not determine hidden surfaces or absolute scale.
- A user-entered reference length is an input, not independent calibration proof.
- An extrusion depth is a user-selected parameter, not a measured object depth.
- Mesh/STEP export does not establish parametric design intent, dimensional accuracy, material suitability, or manufacturing readiness.
- Human review and independent engineering approval remain separate from successful software processing.

## Release gates before taking customer money

### Gate A — secure customer access
- Private repository and private deployment.
- Managed authentication with MFA/passkeys.
- Server-side authorization for every project and artifact.
- Tenant-isolation and cross-tenant denial tests.
- Private object storage and database with encryption and managed keys.
- Malware scanning, upload quotas, isolated processing, and rate limits.
- External append-only audit retention.
- Tested encrypted backup and restore.
- Monitoring, dependency/container/secret scanning, incident response, privacy/retention terms, and independent security review.

### Gate B — dependable deliverables
- Processing jobs linked to project IDs and immutable job IDs.
- Versioned artifact storage with source/output hashes and provenance.
- Reproducible job settings and software-version records.
- Human review and customer acceptance/supersession records.
- Golden-image regression suite and representative customer pilot results.
- Documented support, correction, retention, export, and deletion procedures.

### Gate C — commercial operations
- Pilot acceptance criteria and delivery service definition.
- Validated pricing and unit economics.
- Payment provider integration using hosted checkout; never store card data in LUMEN.
- Subscription/payment lifecycle, invoices/receipts, refunds, cancellations, and account closure.
- Quotas, usage metering, billing reconciliation, and support escalation. Usage-based charges must be based on server-recorded completed jobs, transparent units and limits, idempotent billing events, and a customer-visible usage history; never charge for failed or duplicate jobs.
- Terms, privacy notice, IP/data handling terms, and jurisdiction-specific legal review.

## Immediate implementation sequence

1. Keep the current local app as a development prototype; do not use it for confidential customer uploads.
2. Build project-linked processing jobs, versioned deliverable records, and a server-side usage ledger.\n3. Keep multi-view reconstruction available in Free, but gate downloadable reconstruction packages behind Project. Meter paid compute add-ons only after authenticated account identity, job lifecycle tracking, and billing reconciliation exist.
4. Replace local-only SQLite and temporary-file assumptions with tenant-aware durable storage behind server-side authorization.
5. Add a managed authentication layer and security tests before inviting external users.
6. Run a limited pilot using synthetic, public, or contractually approved non-sensitive material.
7. Validate pricing and delivery economics.
8. Add hosted checkout and subscription controls only after the security and pilot gates pass.

## Current status

The repository currently contains functional research/engineering modules and a Streamlit interface. Its local SQLite registry is metadata-only; the current application does not yet provide customer accounts, tenant isolation, durable private customer-file storage, hosted billing, or production support operations.

**Commercial status: prototype / pre-pilot. Not yet safe to onboard paying customers or confidential customer files.**

## Proposed paywall and feature entitlements

Feature access is enforced through the server-side entitlement module (`lumencad.entitlements`), not merely by hiding navigation. The app must resolve entitlements from a trusted authenticated account and billing adapter. Browser inputs, query parameters, and client-side session edits must never grant a plan.

| Capability | Free | Project | Studio |
|---|---:|---:|---:|
| Basic contour extraction and on-screen preview | Included | Included | Included |
| SVG export | Locked | Included | Included |
| OpenSCAD and provenance exports | Locked | Included | Included |
| Multi-view 3D reconstruction (run + on-screen results) | Included | Included | Included |
| Download multi-view reconstruction package | Locked | Included | Included |
| Single-image 3D inference | Locked | Locked | Included |
| Team workspace and priority processing | Locked | Locked | Included |

These are proposed packaging boundaries, not validated prices. The current development app intentionally resolves every visitor to the FREE plan because there is no customer authentication or trusted billing adapter yet. Consequently, paid features remain unavailable in the prototype; no user can self-select a paid plan. Do not enable paid access until subscription state is verified server-side and tested for payment success, renewal, failed payment, cancellation, refund, and account suspension.

Before public paid launch, also enforce entitlements at every API/job/export boundary, not just the Streamlit interface. Add tests proving a free account cannot invoke premium jobs or retrieve premium artifacts by direct request or guessed identifiers.

## Subscription implementation checkpoint — 2026-12-24

The repository now contains an initial Stripe-to-Supabase subscription activation path:

- `supabase/migrations/202612240002_billing_entitlements.sql` adds a private per-user subscription table, a webhook event idempotency ledger, and a service-role-only RPC for applying verified subscription events.
- `supabase/functions/create-checkout/index.ts` authenticates the Supabase user and creates Stripe Checkout sessions using server-configured Project/Studio Price IDs. The user ID is attached to Stripe subscription metadata.
- `supabase/functions/stripe-webhook/index.ts` verifies Stripe's timestamped HMAC signature, checks the configured Price ID, and applies subscription state through the service-role RPC.
- `supabase/config.toml` requires JWT for checkout and disables JWT only for the webhook endpoint, which independently verifies Stripe signatures.
- The Streamlit app reads the signed-in user's subscription row and exposes Project/Studio checkout actions. A browser redirect never grants an entitlement; paid access comes from the database row written by the verified webhook.
- `UserProjectStore.get_entitlement()` fails closed to Free if the billing table is unavailable, the subscription is absent, or its status is not active/trialing.

### Not yet activated

This code is not a live payment service until the new migration is applied to the owner-controlled Supabase project, both Edge Functions are deployed, Stripe webhook delivery is configured, the production Price IDs and secret values are stored in Supabase secrets, and end-to-end test-mode checkout/webhook/cancellation tests pass. No real payment has been enabled or collected by this repository change. No live customer entitlement has been granted.

Required Supabase Edge Function secrets: `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PROJECT_PRICE_ID`, `STRIPE_STUDIO_PRICE_ID`, `STRIPE_SUCCESS_URL`, `STRIPE_CANCEL_URL`, and `APP_ORIGIN`. Supabase-provided `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_SERVICE_ROLE_KEY` must be available to the relevant functions. Never commit secret values.

**Release rule:** first validate in Stripe test mode. Keep paid downloads locked until signed webhook delivery, subscription state, account isolation, cancellation, payment failure, duplicate delivery, and refund handling have passed live integration tests. The current webhook path handles subscription create/update/delete events; invoice/refund reconciliation and customer self-service billing management remain future integration work.
