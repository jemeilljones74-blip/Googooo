import test from "node:test";
import assert from "node:assert/strict";
import worker from "../cloudflare/worker.js";

test("health endpoint reports gateway health without contacting upstream", async () => {
  const response = await worker.fetch(new Request("https://gateway.example/healthz"), {});
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), {
    service: "lumencad-gateway",
    status: "ok"
  });
});

test("default Railway origin proxies application paths and query strings", async () => {
  const originalFetch = globalThis.fetch;
  let requestedUrl;
  globalThis.fetch = async request => {
    requestedUrl = request.url;
    return new Response("LUMEN CAD upstream", { status: 200 });
  };
  try {
    const response = await worker.fetch(
      new Request("https://gateway.example/workspace?mode=3d"),
      {}
    );
    assert.equal(response.status, 200);
    assert.equal(await response.text(), "LUMEN CAD upstream");
    assert.equal(
      requestedUrl,
      "https://lumen-cad-app-production.up.railway.app/workspace?mode=3d"
    );
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("rejects non-HTTPS upstream overrides", async () => {
  const response = await worker.fetch(
    new Request("https://gateway.example/"),
    { LUMENCAD_ORIGIN: "http://localhost:8080" }
  );
  assert.equal(response.status, 503);
  assert.equal((await response.json()).status, "upstream_not_configured");
});

test("returns 502 when the configured upstream cannot be reached", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => { throw new Error("upstream unavailable"); };
  try {
    const response = await worker.fetch(new Request("https://gateway.example/"), {});
    assert.equal(response.status, 502);
    assert.equal((await response.json()).status, "upstream_unavailable");
  } finally {
    globalThis.fetch = originalFetch;
  }
});
