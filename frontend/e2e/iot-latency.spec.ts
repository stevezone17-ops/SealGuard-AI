import { expect, test } from "@playwright/test";
import { writeFileSync } from "node:fs";

type Trace = {event:{sequence:number; run_id:string; event_time:string};
  ingested_at:string; streamed_at:string; rendered_at_ms:number};

test("measures MQTT publication through browser rendering", async ({page, request}, info) => {
  test.skip(process.env.SEALGUARD_TEST_MQTT_BROWSER !== "1" || info.project.name !== "desktop",
    "Requires local MQTT and a synchronized desktop browser");
  test.setTimeout(65000);
  await page.addInitScript(() => {
    const traces: Trace[] = [];
    Object.assign(window, {sealguardTraces:traces});
    window.addEventListener("sealguard:telemetry-rendered", event =>
      traces.push((event as CustomEvent<Trace>).detail));
  });
  await page.goto("/dashboard/digital-twin");
  await expect(page.getByText("mqtt · connected")).toBeVisible();
  const response = await request.post("/api/iot/simulation", {data:{
    action:"start", config:{seconds:36,sample_hz:2},
  }});
  expect(response.ok()).toBe(true);
  const {run_id:runId} = await response.json();
  try {
    const collect = () => page.evaluate(run => {
      const traces = (window as Window & {sealguardTraces?:Trace[]}).sealguardTraces ?? [];
      return [...new Map(traces.filter(t => t.event.run_id === run)
        .map(t => [t.event.sequence,t])).values()];
    },runId);
    await expect.poll(async () => (await collect()).length, {timeout:43000}).toBeGreaterThanOrEqual(24);
    const traces = await collect();
    const latencies = traces.map(t => t.rendered_at_ms - Date.parse(t.event.event_time)).sort((a,b) => a-b);
    expect(latencies[0]).toBeGreaterThanOrEqual(0);
    const quantile = (q:number) => latencies[Math.ceil(q*latencies.length)-1];
    const elapsed = (traces.at(-1)!.rendered_at_ms - traces[0].rendered_at_ms)/1000;
    const status = await (await request.get("/api/iot/status")).json();
    const result = {samples:traces.length,p50_ms:quantile(.5),p95_ms:quantile(.95),
      p99_ms:quantile(.99),rendered_samples_per_second:(traces.length-1)/elapsed,
      backend_counters:status.counters,traces};
    writeFileSync(info.outputPath("iot-latency.json"),JSON.stringify(result,null,2));
    const {traces:raw, ...summary} = result;
    console.log(JSON.stringify({...summary,raw_samples:raw.length}));
  } finally {
    await request.post("/api/iot/simulation", {data:{action:"reset"}});
  }
});
