import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("displays real predictions or the unavailable state", async ({ page },info) => {
  test.setTimeout(90000);
  await page.goto("/dashboard/predictive-maintenance");
  const run = page.getByRole("button", { name: "Run prediction" });
  await expect(page.getByText("Synthetic AI4I benchmark", { exact: false })).toBeVisible();
  if (await run.isDisabled()) {
    await expect(page.getByText("Prediction model unavailable.", { exact: true })).toBeVisible();
  } else {
    await page.getByLabel("Air temperature (K)").fill("300");
    await page.getByLabel("Process temperature (K)").fill("310");
    await page.getByLabel("Rotational speed (rpm)").fill("1500");
    await page.getByLabel("Torque (Nm)").fill("40");
    await page.getByLabel("Tool wear (min)").fill("30");
    await run.click();
    await expect(page.getByText("Calibrated failure probability", { exact: false })).toBeVisible({
      timeout: 65000,
    });
  }
  await page.getByRole("link", { name: "Model Performance" }).click();
  await expect(page.getByRole("heading", { name: "Model Performance" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Held-out model results" })).toBeVisible();
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({path:info.outputPath("model-performance.png"),fullPage:true});
});
