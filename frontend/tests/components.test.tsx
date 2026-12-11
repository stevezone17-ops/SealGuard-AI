import assert from "node:assert/strict";
import { test } from "node:test";
import { renderToStaticMarkup } from "react-dom/server";
import Loading from "../app/dashboard/loading";
import { ServiceStatus } from "../components/service-status";

test("service status presents connection and failure states", () => {
  const online = renderToStaticMarkup(
    <ServiceStatus status={{ api_version: "1.0.0", environment: "test", modules: [] }} />,
  );
  assert.match(online, /role="status".*API connected/);
  assert.match(renderToStaticMarkup(<ServiceStatus status={null} />), /role="alert".*Backend unavailable/);
});

test("dashboard loading state is announced", () => {
  assert.match(renderToStaticMarkup(<Loading />), /role="status".*Checking backend connection/);
});
