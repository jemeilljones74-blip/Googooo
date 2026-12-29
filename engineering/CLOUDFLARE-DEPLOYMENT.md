# LUMEN CAD Cloudflare deployment

## Architecture

LUMEN CAD is a Python/Streamlit application with Open3D and OpenCV dependencies. It must run in its existing Docker container on a container-capable host. Wrangler must not attempt to publish the Python repository as a static HTML directory.

This repository configures Cloudflare as a Worker reverse-proxy gateway. The Worker forwards requests to the separately running Streamlit container.

## Cloudflare build settings

- Framework preset: None / Other (not a static-site framework).
- Build command: leave empty.
- Deploy command: `npx wrangler deploy`.
- Wrangler configuration: repository-root `wrangler.jsonc`.

Do not use `npx wrangler preview` as the production deploy command. The config includes the empty `previews` block required by the reported Preview configuration error.

## Required upstream setting

The existing LUMEN CAD production service is already hosted on Railway at:

- `https://lumen-cad-app-production.up.railway.app`

The repository-root `wrangler.jsonc` sets this public HTTPS origin as the Worker variable `LUMENCAD_ORIGIN`. If the Railway domain changes, update that value to the current service origin. Do not include credentials, query strings, or a path. The Worker rejects non-HTTPS origins. The Railway app listens on port 8080 and its Streamlit health endpoint is `/_stcore/health`.

The `/healthz` endpoint confirms Worker process health. Application routes are proxied to Railway; end-to-end health still requires checking the Railway origin and the proxied application route.

## Verification

1. Deploy the Docker image to a container-capable host.
2. Confirm `https://<container-origin>/_stcore/health` returns HTTP 200.
3. Keep the default Railway origin, or set `LUMENCAD_ORIGIN` only if the application is moved.
4. Deploy with `npx wrangler deploy`.
5. Check `https://<worker-hostname>/healthz` for Worker health.
6. Open the Worker hostname and verify the Streamlit UI and a real geometry workflow.

A successful Worker deployment alone does not prove that the upstream container is available or that geometry outputs are dimensionally calibrated.
