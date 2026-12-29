# LUMEN CAD Launch System

## Launch architecture: one app, two doors

LUMEN CAD uses a progressive-release architecture so a DNS or edge-gateway issue cannot block access to the application.

1. **Primary app origin — Railway.** The Streamlit application, persistent project store, authentication and geometry pipeline run here. This is the canonical application runtime.
2. **Public edge door — Cloudflare Worker.** The Worker forwards requests to the Railway origin. It is a lightweight gateway, not a second copy of the app.
3. **Release controller — GitHub Actions.** The release workflow tests the Worker, validates Wrangler configuration, and deploys it when Cloudflare credentials are configured.
4. **Custom domain — optional final routing step.** Attach the chosen domain to the Worker after the Worker is live and its health endpoint responds.

## Why this avoids the previous deployment error

The Worker is configured with a JavaScript entry point in `wrangler.jsonc`. It is not a static website. Do not use `wrangler pages deploy`, do not set a static build-output directory, and do not ask Wrangler to discover an HTML folder.

The deploy command is:

```bash
npm ci
npm run test:worker
npx wrangler deploy
```

The repository's Wrangler configuration declares `main: cloudflare/worker.js`, so Wrangler deploys the Worker bundle directly.

## Release sequence

### A. Immediate private/controlled launch
- Open the Railway app URL.
- Sign in with the configured authentication provider.
- Create a sample project from a non-sensitive test image.
- Verify contour review, calibration evidence, exports and project save/restore.
- Use test data only; do not upload confidential customer or engineering IP during initial validation.

### B. Public beta
- Deploy the Cloudflare Worker using GitHub Actions.
- Verify `/healthz` returns HTTP 200 and `{"service":"lumencad-gateway","status":"ok"}`.
- Verify the Worker root path forwards to the Railway app and that login/session behavior survives the proxy.
- Attach the selected custom domain only after those checks pass.
- Invite a small group of testers and collect reproducible issue reports.

### C. Production release gate
- Confirm persistent storage and backup/restore.
- Confirm authentication and per-user project isolation.
- Confirm upload limits, error handling and dependency/license notices.
- Confirm a clean Docker build and complete CI suite.
- Confirm the production URL, TLS, health endpoint and a real end-to-end project export.
- Keep dimensional outputs explicitly labeled as pixel-scale, candidate-calibrated or independently verified. Never label a one-image reconstruction as manufacturing-ready without appropriate metrology.

## Required GitHub Actions secrets

Set these repository Actions secrets to enable automated Cloudflare deployment:
- `CLOUDFLARE_API_TOKEN`: scoped to deploy Workers for the target account.
- `CLOUDFLARE_ACCOUNT_ID`: target Cloudflare account identifier.

No token is stored in source control. If either secret is absent, the workflow still runs tests and configuration validation and explains why deployment was skipped.

## Operational endpoints

- Worker health: `/healthz`
- Railway application health: `/_stcore/health`

The Worker health check proves only that the edge process responds. The Railway health check proves the app process responds. A production release requires both, plus a browser-based end-to-end test.
