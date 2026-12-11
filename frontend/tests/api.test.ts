import assert from "node:assert/strict";
import { test } from "node:test";
import { getDatasetStatus, getSystemStatus } from "../lib/api";

test("decodes a valid status response and disables caching", async context => {
  const body = { api_version: "1.0.0", environment: "test", modules: [] };
  const fetch = context.mock.method(globalThis, "fetch", async (url: URL, init: RequestInit) => {
    assert.equal(url.pathname, "/api/v1/status");
    assert.equal(init.cache, "no-store");
    assert.ok(init.signal);
    return Response.json(body);
  });
  assert.deepEqual(await getSystemStatus(), body);
  assert.equal(fetch.mock.callCount(), 1);
});

test("rejects a malformed module response", async context => {
  context.mock.method(globalThis, "fetch", async () =>
    Response.json({ api_version: "1.0.0", environment: "test", modules: [{ state: "ready" }] }),
  );
  assert.equal(await getSystemStatus(), null);
});

test("handles server errors", async context => {
  context.mock.method(globalThis, "fetch", async () => new Response(null, { status: 503 }));
  assert.equal(await getSystemStatus(), null);
});

test("handles connectivity errors", async context => {
  context.mock.method(globalThis, "fetch", async () => { throw new Error("Connection refused"); });
  assert.equal(await getSystemStatus(), null);
});

test("reads dataset readiness and keeps missing record counts null", async context => {
  const body = [{ id: "oring", version: "planned", readiness: "unavailable", records: null,
    limitation: "Collection pending." }];
  context.mock.method(globalThis, "fetch", async (url: URL, init: RequestInit) => {
    assert.equal(url.pathname, "/api/v1/datasets/status");
    assert.equal(init.cache, "no-store");
    return Response.json(body);
  });
  assert.deepEqual(await getDatasetStatus(), body);
});
