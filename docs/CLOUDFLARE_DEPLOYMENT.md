# Cloudflare deployment for LUMEN CAD

## Architecture

LUMEN CAD is a Python/Streamlit application with Open3D and OpenCV dependencies. It is not a static HTML/CSS/JavaScript site and must not be deployed with Wrangler's static-assets default. The existing `Dockerfile` is the application runtime and should remain deployed on a container host (the repository's existing deployment configuration references Railway).

Cloudflare runs a small Worker gateway that forwards HTTP and WebSocket requests to that container service. This avoids asking Workers to run Python, Docker, Streamlit, or Open3D.

## Worker deployment

The root `wrangler.jsonc` declares an actual Worker entry point and the required empty `previews` configuration. Deploy with:

```sh
npx wrangler deploy
```

In Cloudflare Workers settings, add a Worker variable named `LUMENCAD_ORIGIN` whose value is the HTTPS origin of the already-running LUMEN CAD Streamlit container, for example the Railway-provided service domain. Do not include credentials or tokens in this variable. Keep the origin service's access controls enabled as appropriate.

The Worker returns HTTP 503 until `LUMENCAD_ORIGIN` is configured. It validates that the origin is HTTPS and forwards the original path, query string, HTTP method, headers, body, and WebSocket upgrade request.

## Cloudflare build settings

- Framework preset: **None** (or a custom Worker configuration that reads the root `wrangler.jsonc`).
- Build command: `npx wrangler deploy`.
- Build output directory: **leave empty**. This is a Worker, not a static-site build.
- Root directory: repository root.
- Do not use `npx wrangler preview` as the deployment command.

If the Cloudflare project is a Pages project rather than a Workers project, do not point Pages at this repository as a static site. Create/deploy the Worker service instead.

## Release verification

1. Confirm the container host reports the Streamlit service healthy on its public HTTPS origin.
2. Set `LUMENCAD_ORIGIN` in the Worker environment.
3. Deploy the Worker.
4. Open the Worker URL and confirm the Streamlit app loads.
5. Verify sign-in, upload, geometry processing, and artifact downloads through the proxied domain.

A successful Worker deployment alone does not prove the upstream application is healthy. Do not mark production complete until the end-to-end checks above pass.
