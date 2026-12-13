import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("reviews a local image while benchmark evaluation is pending", async ({page}) => {
  await page.goto("/dashboard/visual-inspection");
  await expect(page.getByRole("status").filter({hasText:"Model unavailable"})).toBeVisible();
  const file = page.getByLabel("Drop an image or select a file");
  await file.setInputFiles({name:"sample.txt", mimeType:"text/plain", buffer:Buffer.from("fixture")});
  await expect(page.getByText(/Choose a JPEG/)).toBeVisible();
  await file.setInputFiles({name:"fixture.png", mimeType:"image/png", buffer:Buffer.from(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aS1sAAAAASUVORK5CYII=", "base64")});
  await expect(page.getByAltText("Uploaded component")).toBeVisible();
  await expect(page.getByRole("button", {name:"Inspect image"})).toBeDisabled();
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa"]).analyze()).violations).toEqual([]);
});
