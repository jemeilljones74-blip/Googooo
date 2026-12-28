/**
 * LUMEN CAD edge gateway.
 * The Python/Streamlit application remains on its container host.
 * Configure LUMENCAD_ORIGIN as a Worker environment variable, e.g.
 * https://<your-railway-service-domain>.
 */
export default {
  async fetch(request, env) {
    const configuredOrigin = env.LUMENCAD_ORIGIN;
    if (!configuredOrigin) {
      return new Response(
        "LUMEN CAD gateway is deployed, but its application origin is not configured. Set the LUMENCAD_ORIGIN Worker variable to the HTTPS URL of the running Streamlit service.",
        { status: 503, headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" } }
      );
    }

    let origin;
    try {
      origin = new URL(configuredOrigin);
    } catch {
      return new Response("LUMENCAD_ORIGIN must be a valid HTTPS URL.", {
        status: 500,
        headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" }
      });
    }
    if (origin.protocol !== "https:") {
      return new Response("LUMENCAD_ORIGIN must use HTTPS.", {
        status: 500,
        headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" }
      });
    }

    const incoming = new URL(request.url);
    origin.pathname = incoming.pathname;
    origin.search = incoming.search;
    const upstreamRequest = new Request(origin.toString(), request);
    return fetch(upstreamRequest);
  }
};
