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

After the Docker container is deployed and healthy on a container-capable host, set the Worker variable:

- Name: `LUMENCAD_ORIGIN`
- Value: the container's public HTTPS origin, for example `https://your-service.example.com` (replace with the actual assigned origin).

Do not include credentials, query strings, or a path in this value. The Worker rejects non-HTTPS origins. Configure the container to listen on port 8080 and make sure its Streamlit health endpoint `/_stcore/health` responds successfully.

Until `LUMENCAD_ORIGIN` is set, `/healthz` confirms that the Worker is running and other application routes intentionally return HTTP 503. This prevents a misleading deployment success from being mistaken for a working application.

## Verification

1. Deploy the Docker image to a container-capable host.
2. Confirm `https://<container-origin>/_stcore/health` returns HTTP 200.
3. Set `LUMENCAD_ORIGIN` in the Cloudflare Worker settings.
4. Deploy with `npx wrangler deploy`.
5. Check `https://<worker-hostname>/healthz` for Worker health.
6. Open the Worker hostname and verify the Streamlit UI and a real geometry workflow.

A successful Worker deployment alone does not prove that the upstream container is available or that geometry outputs are dimensionally calibrated.
