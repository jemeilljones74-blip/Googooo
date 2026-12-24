# LUMEN CAD — Operator Runbook

**Application:** Streamlit container, TCP 8501  
**Health endpoint:** `/_stcore/health`  
**Release posture:** controlled private pilot only after every applicable gate below passes. This runbook does not authorize public onboarding.

## 1. Build and smoke-test the exact release

Use a clean checkout of the intended commit. Record its full Git SHA.

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e ".[app]"
pytest -q
docker build -t lumencad:<release-sha> .
docker run --rm -p 8501:8501 lumencad:<release-sha>
```

In another terminal:

```bash
curl --fail http://127.0.0.1:8501/_stcore/health
```

The health endpoint proves the Streamlit process responds; it does not prove Supabase, object storage, COLMAP, billing, or tenant isolation is operational.

## 2. Configure Supabase in a dedicated project

1. Create a dedicated Supabase project controlled by the company.
2. Configure email confirmation, password policy, session lifetime, MFA policy, and authorized redirect URLs in Supabase Auth.
3. Review `supabase/migrations/202612240001_tenant_foundation.sql` against the current Supabase schema and Storage policies.
4. Apply the migration through the Supabase CLI from a controlled administrator workstation:

   ```bash
   supabase link --project-ref <PROJECT_REF>
   supabase db push
   ```

5. In the SQL editor, verify RLS is enabled on `profiles`, `projects`, and `project_events`; confirm the `lumen-cad-private` bucket is private; inspect all policies and triggers.
6. Run cross-account tests with two independent test accounts: neither account may list, read, update, delete, sign, or upload into the other's project or object prefix.
7. Confirm email verification and expired-session refresh behavior with real test accounts.

Do not put a Supabase service-role key in Streamlit secrets or browser-visible code. The current app uses the anon key and the signed-in user's access token. Store `SUPABASE_URL` and `SUPABASE_ANON_KEY` in the host's encrypted secret manager.

## 3. Configure the container host

The runtime must support a Python container, long-running jobs, outbound network access required by the selected reconstruction workflow, and adequate CPU/RAM/disk. It must not be deployed as an edge Worker.

- Build from the reviewed Dockerfile and pin the deployed image to the recorded commit.
- Expose port 8501 only behind HTTPS termination.
- Set the platform health check to `/_stcore/health`.
- Set CPU, memory, disk, concurrency, request, and job time limits.
- Keep temporary reconstruction data ephemeral and remove it after the job.
- Do not mount a shared writable directory as a cross-customer deliverable store.
- Configure logs and alerts without recording passwords, access tokens, private images, or customer geometry.

## 4. Paid features remain disabled

The current entitlement module is a feature-policy boundary, not a payment integration. No checkout, subscription verification, webhook handler, refund flow, tax calculation, or reconciliation system is connected.

Do not accept payment or enable paid downloads until all of the following exist and have passed tests:

- A selected payment provider and company-controlled merchant account.
- Server-side checkout-session creation using server-controlled product and price IDs.
- Webhook signature verification using a secret stored only in the host secret manager.
- Durable event-ID deduplication, replay protection, and idempotent subscription state transitions.
- Verified mapping of provider customer/subscription IDs to authenticated account IDs.
- Cancellation, failed-payment, refund, chargeback, grace-period, and plan-change handling.
- Server-side entitlement lookup on every paid export/download request.
- Tests proving forged browser state, replayed events, stale subscriptions, and cross-account IDs cannot unlock features.
- Published pricing, customer terms, privacy/retention policy, support and refund process, and appropriate legal/accounting review.

Keep the free multi-view reconstruction and on-screen review path available. The paid tier may unlock export/package downloads and other clearly described premium functions only after the billing gate passes.

## 5. Pilot acceptance test

Use synthetic, non-confidential sample assets until privacy, retention, and security controls have been reviewed. Execute and record:

- New account, verified sign-in, sign-out, expired session, and password reset.
- Account A and Account B isolation for every project and storage operation.
- Private bucket access using both valid and foreign/expired signed URLs.
- Upload rejection for invalid signatures, oversized payloads, unsupported types, and malicious test samples.
- Multi-view run with a fixed, versioned image set; capture output hashes, camera/scale assumptions, limitations, and timing.
- Job interruption, retry, duplicate submission, and cleanup.
- Export manifest/hash verification and reproducibility from the recorded source/configuration.
- Backup restore and incident-response tabletop exercise.
- Accessibility, browser/device, load, and resource-limit checks.

Record evidence, commit SHA, test data version, operator, result, and defects in the Development Record. Do not describe inferred or uncalibrated geometry as measured or manufacturing-ready.

## 6. Rollback

- Keep the previous known-good container image and its commit SHA.
- If health checks fail or a security incident occurs, stop new jobs and route traffic away from the release.
- Preserve logs and incident evidence without copying secrets or customer content into Git.
- Revert to the last known-good image only after checking database compatibility. Database migrations may not be safely reversible; take a verified backup before schema changes.
- Rotate exposed credentials immediately and document the incident.

## 7. Release authorization record

A release record must identify the deployed commit and image digest, environment, migration version, completed acceptance tests, unresolved defects, security reviewer, operational owner, and approval date. No approval is implied by a successful build or by this document.
