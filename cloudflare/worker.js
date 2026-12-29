const HOP_BY_HOP_HEADERS = new Set([
  "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
  "te", "trailer", "transfer-encoding", "upgrade"
]);

function configuredOrigin(value) {
  if (!value) return null;
  let origin;
  try {
    origin = new URL(value);
  } catch {
    return null;
  }
  if (origin.protocol !== "https:" || origin.username || origin.password) return null;
  return origin;
}

export default {
  async fetch(request, env) {
    const incoming = new URL(request.url);

    if (incoming.pathname === "/healthz") {
      return Response.json({ service: "lumencad-gateway", status: "ok" });
    }

    const origin = configuredOrigin(env.LUMENCAD_ORIGIN || "https://lumen-cad-app-production.up.railway.app");
    if (!origin) {
      return Response.json({
        service: "lumencad-gateway",
        status: "upstream_not_configured",
        message: "Set LUMENCAD_ORIGIN to override the default Railway application origin."
      }, { status: 503 });
    }

    const target = new URL(incoming.pathname + incoming.search, origin);
    const headers = new Headers(request.headers);
    for (const name of HOP_BY_HOP_HEADERS) headers.delete(name);
    headers.set("x-forwarded-host", incoming.host);
    headers.set("x-forwarded-proto", incoming.protocol.slice(0, -1));

    const upstreamRequest = new Request(target, request);
    const safeRequest = new Request(upstreamRequest, { headers, redirect: "manual" });

    try {
      const response = await fetch(safeRequest);
      const responseHeaders = new Headers(response.headers);
      for (const name of HOP_BY_HOP_HEADERS) responseHeaders.delete(name);
      return new Response(response.body, {
        status: response.status,
        statusText: response.statusText,
        headers: responseHeaders
      });
    } catch {
      return Response.json({
        service: "lumencad-gateway",
        status: "upstream_unavailable"
      }, { status: 502 });
    }
  }
};
