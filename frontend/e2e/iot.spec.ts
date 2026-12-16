import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import {writeFile} from "node:fs/promises";

test("runs a simulated asset and navigates its sensors", async ({page, request},info) => {
  await page.goto("/dashboard/digital-twin");
  await expect(page.getByText("SIMULATED TELEMETRY", {exact:true})).toBeVisible();
  await page.getByRole("button", {name:"reset",exact:true}).click();
  await expect(page.getByText("Simulation state · idle")).toBeVisible();
  await page.getByRole("button", {name:"start",exact:true}).click();
  try {
    await expect(page.getByText("Simulation state · running")).toBeVisible();
    await expect(page.getByRole("img", {name:/pressure history/})).toBeVisible();
    await page.getByRole("button", {name:"Cooler",exact:true}).click();
    await expect(page.getByRole("button", {name:"Cooler",exact:true})).toHaveAttribute("aria-pressed","true");
    await page.getByRole("combobox", {name:"Sensor",exact:true}).selectOption("fluid_temperature");
    await expect(page.getByRole("img", {name:/fluid_temperature history/})).toBeVisible();
    await page.getByLabel("Visible samples").selectOption("25");
    await page.getByRole("combobox",{name:"Chart style",exact:true}).selectOption("area");
    await expect(page.locator(".ui-chart polygon").first()).toBeVisible();
    await page.getByRole("combobox",{name:"Compare sensor",exact:true}).selectOption("pressure");
    await expect(page.getByRole("img",{name:/pressure comparison/})).toBeVisible();
    const updates=[];
    for(const size of [50,100,200,25,50]){
      const start=performance.now();
      await page.getByLabel("Visible samples").first().selectOption(String(size));
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      updates.push(performance.now()-start);
    }
    await writeFile(info.outputPath("chart-performance.json"),JSON.stringify({action_to_two_frames_ms:updates,
      conditions:"Five native sample-window selections; automation and frame scheduling included; bounded local simulator history, not a maximum-throughput benchmark."},null,2));
    await page.screenshot({path:info.outputPath("sensor-explorer.png"),fullPage:true});
    expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
  } finally {
    await request.post("/api/iot/simulation", {data:{action:"reset"}});
  }
});
