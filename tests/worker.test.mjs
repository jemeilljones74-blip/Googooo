import test from "node:test";
import assert from "node:assert/strict";
import worker from "../cloudflare/worker.js";

test("health endpoint reports gateway health without an upstream", async () => {
  const response = await worker.fetch(new Request("https://gateway.example/healthz"), {});
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), {
    service: "lumencad-gateway",
    status: "ok"
  });
});

test("application routes fail clearly until the container origin is configured", async () => {
  const response = await worker.fetch(new Request("https://gateway.example/"), {});
  assert.equal(response.status, 503);
  assert.equal((await response.json()).status, "upstream_not_configured");
});

test("rejects non-HTTPS upstream origins", async () => {
  const response = await worker.fetch(
    new Request("https://gateway.example/"),
    { LUMENCAD_ORIGIN: "http://localhost:8080" }
  );
  assert.equal(response.status, 503);
  assert.equal((await response.json()).status, "upstream_not_configured");
});
