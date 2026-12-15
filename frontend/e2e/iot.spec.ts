import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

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
    await page.getByRole("combobox",{name:"Compare sensor",exact:true}).selectOption("pressure");
    await expect(page.getByRole("img",{name:/pressure comparison/})).toBeVisible();
    await page.screenshot({path:info.outputPath("sensor-explorer.png"),fullPage:true});
    expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa"]).analyze()).violations).toEqual([]);
  } finally {
    await request.post("/api/iot/simulation", {data:{action:"reset"}});
  }
});
