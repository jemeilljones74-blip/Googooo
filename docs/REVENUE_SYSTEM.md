# LUMEN CAD — Independent Revenue System

**Product owner:** LUMEN CAD  
**Commercial boundary:** LUMEN CAD is marketed and billed as an independent product. MAL Ventures may remain its parent but is not a required purchase channel.  
**Status:** Revenue architecture and offer design; payment activation is blocked until the owner supplies provider credentials and approves commercial terms.

## 1. Customer and offer architecture

| Offer | Customer | Included value | Revenue model | Launch state |
|---|---|---|---|---|
| Explorer | Individual learners and evaluators | Limited image-to-profile workflow, preview, non-commercial evaluation | Free acquisition tier | Offer definition only |
| Project Engineering Package | Makers, designers, small businesses | Saved project, reviewed SVG/SCAD, provenance manifest, optional verified STL and project ZIP | One-time purchase per deliverable/package | Requires protected delivery + checkout |
| Studio | Professional users and small teams | Higher project capacity, batch workflows, advanced exports, team collaboration when available | Recurring subscription | Do not sell features that are not shipped |
| Enterprise | Engineering organizations | Tenant administration, commercial licensing, support/SLA only when staffed, procurement and security review | Annual contract / negotiated license | Sales-led; contract required |

No dollar prices are pre-approved or recorded. Do not invent prices, promise manufacturing qualification, or sell capabilities that are not present in production. Price research and owner approval are prerequisites to public paid checkout.

## 2. Acquisition and conversion funnel

1. Dedicated LUMEN CAD landing page and product identity, separate from MAL Ventures' other services.
2. Clear demo: upload image → inspect candidate contours → review/calibrate → export project package.
3. Free Explorer onboarding with explicit limits and honest reconstruction caveats.
4. Upgrade prompts at value moments: reviewed export, batch use, saved-project capacity, and commercial/team use.
5. Project purchase and subscription checkout through a hosted payment page.
6. Provider-signed webhook verifies payment; only then grant entitlements.
7. Protected download route checks authenticated owner, paid entitlement, project/package ID, and expiry.
8. Receipt, cancellation, refund, renewal, and failed-payment lifecycle.
9. Customer support and refund policy surfaced before purchase.

## 3. Revenue infrastructure — required components

- Provider-hosted checkout; never collect or store card numbers in LUMEN CAD.
- Server-side price/product IDs mapped to owner-approved catalog entries. Never accept a client-supplied amount.
- Signed webhook verification, idempotency keys, event replay protection, and durable event ledger.
- Subscription state machine: pending, active, past_due, canceled, expired, refunded.
- Entitlement service: product/feature limits resolved server-side on every protected action.
- Paid project delivery: private object storage, short-lived signed URLs, ownership checks, immutable artifact hashes.
- Tenant isolation and audit trail for checkout, entitlement changes, download, refund, and admin action.
- Tax, invoicing, privacy, terms, refund/cancellation, and support policies reviewed for the markets served.

## 4. Security and reliability acceptance

- Checkout session is created server-side from a fixed catalog key; amount and currency are never accepted from browser input.
- Webhook signature is verified against the raw request body before processing.
- Duplicate and out-of-order webhook events cannot duplicate grants or reactivate canceled access.
- User identity is derived from the authenticated principal, not metadata supplied by the browser.
- Entitlements are checked server-side for every paid export/download.
- Cross-tenant access tests cover project IDs, artifact IDs, and checkout references.
- Refund and chargeback events revoke or suspend the corresponding entitlement according to policy.
- No secrets are committed to Git; use Railway service variables.
- Backups and restore drills cover billing records and entitlements as well as project files.
- Payment sandbox tests pass before live mode; a small controlled live transaction and refund are separately approved.

## 5. Operational and commercial coverage

Before taking payment, publish and review:
- Terms of service and acceptable-use policy.
- Privacy notice and data retention/deletion process.
- Refund, cancellation, and subscription renewal terms.
- Support contact, response expectations, and incident process.
- Product capability matrix and export limitations.
- Engineering-use notice: image-derived output is not certified engineering data or manufacturing approval.
- Tax treatment, receipts, bookkeeping reconciliation, and jurisdictional obligations.

Track: visitor-to-signup, activation, first successful export, free-to-paid conversion, project purchase conversion, recurring revenue, churn, refunds, failed payments, support load, gross margin, and paid-delivery failure rate. Do not report revenue until payment settlement is reconciled with provider records.

## 6. Owner decisions / external prerequisites

These are genuine blockers, not code tasks that can be fabricated:
1. Select/authorize payment provider and create its merchant account.
2. Supply provider credentials through Railway secret variables (never chat or source code).
3. Approve price points, currency, free-tier limits, cancellation/refund policy, and commercial license wording.
4. Confirm the business/legal entity and tax details that the provider requires.
5. Approve live-mode activation after sandbox acceptance.

Until those are complete, keep paid checkout disabled and show a transparent “Paid plans opening soon / request access” path. Do not simulate purchases, mark unpaid users as paid, or claim revenue has been generated.

## 7. Release gates

**R0 — Offer ready:** landing copy, demo, tier matrix, pricing and policies approved.  
**R1 — Sandbox ready:** provider sandbox, checkout, signed webhooks, entitlement state machine, protected download tests.  
**R2 — Private beta:** invited customers, support workflow, refunds/cancellations tested, audit and reconciliation verified.  
**R3 — Live revenue:** owner authorizes live mode, one real transaction and refund are reconciled, then public paid checkout enabled.  
**R4 — Scale:** funnel and reliability metrics reviewed; expand Studio/Enterprise only when corresponding features and support capacity exist.

**Current truth:** The repository has authentication and owner-scoped project storage foundations. It does not yet contain a verified payment integration, paid entitlement enforcement, protected paid-download workflow, or a live storefront. Production deployment of the CAD application is not evidence that revenue collection is operational.
