import assert from "node:assert/strict";
import { test } from "node:test";
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { BenchmarkPrediction } from "../components/benchmark-prediction";

test("keeps prediction disabled without a local model", () => {
  const html = renderToStaticMarkup(<BenchmarkPrediction hydraulic={false} models={[]} cycles={[]} />);
  assert.match(html, /Prediction model unavailable/);
  assert.match(html, /<button[^>]+disabled/);
  assert.match(html, /Air temperature \(K\)/);
});

test("renders a validated hydraulic cycle and its supported labels", () => {
  const html = renderToStaticMarkup(<BenchmarkPrediction hydraulic
    models={[{ id: "hydraulic-valve", status: "ready", classes: [73, 80, 90, 100] }]} cycles={[1324]} />);
  assert.match(html, /<option value="1324">1324<\/option>/);
  assert.match(html, /Supported labels 73, 80, 90, 100/);
});
