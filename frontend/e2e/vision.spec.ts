import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { existsSync } from "node:fs";

test("renders a genuine local benchmark inspection", async ({page, request}) => {
  test.setTimeout(90000);
  const sample = "../data/raw/mvtec/metal_nut/test/bent/000.png";
  const inventory = await request.get("/api/vision/models");
  const {models} = await inventory.json();
  test.skip(!existsSync(sample) || !models.includes("autoencoder-224-5"),
    "Requires the local benchmark and evaluated autoencoder");
  await page.goto("/dashboard/visual-inspection");
  await page.getByLabel("Inspection model").selectOption("autoencoder-224-5");
  await page.getByLabel("Drop an image or select a file").setInputFiles(sample);
  await page.getByRole("button", {name:"Inspect image"}).click();
  await expect(page.getByText("Anomaly score", {exact:true})).toBeVisible({timeout:60000});
  await expect(page.getByAltText("Model anomaly heatmap")).toBeVisible();
  await expect(page.getByAltText("Thresholded anomaly mask")).toBeVisible();
  await expect(page.getByRole("region",{name:"Anomaly heatmap color scale"})).toBeVisible();
  await expect(page.getByText(/clip\(anomaly_score/)).toBeVisible();
  await page.getByLabel("Overlay opacity").focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.getByAltText("Model anomaly heatmap")).toHaveCSS("opacity", "0.5");
});

test("reviews a local image while benchmark evaluation is pending", async ({page},info) => {
  await page.route("**/api/vision/models", route => route.fulfill({json:{models:[]}}));
  await page.goto("/dashboard/visual-inspection");
  await expect(page.getByRole("status").filter({hasText:"Model unavailable"})).toBeVisible();
  const file = page.getByLabel("Drop an image or select a file");
  await file.setInputFiles({name:"sample.txt", mimeType:"text/plain", buffer:Buffer.from("fixture")});
  await expect(page.getByText(/Choose a JPEG/)).toBeVisible();
  await file.focus();
  await file.setInputFiles({name:"fixture.png", mimeType:"image/png", buffer:Buffer.from(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aS1sAAAAASUVORK5CYII=", "base64")});
  await expect(page.getByAltText("Uploaded component")).toBeVisible();
  await expect(file).toBeFocused();
  await expect(page.getByRole("button", {name:"Inspect image"})).toBeDisabled();
  await page.getByLabel("Image zoom").selectOption("2");
  await page.getByRole("button",{name:"Reset image view"}).click();
  await expect(page.getByLabel("Image zoom")).toHaveValue("1");
  await page.screenshot({path:info.outputPath("inspection-fixture.png"),fullPage:true});
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
});
