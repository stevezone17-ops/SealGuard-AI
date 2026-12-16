import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("navigates from landing through the live dashboard to every planned module", async ({ page }, testInfo) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Industrial sealing intelligence" })).toBeVisible();
  const noHorizontalOverflow = () =>
    page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth);
  expect(await noHorizontalOverflow()).toBe(true);
  expect((await new AxeBuilder({ page }).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({ path: testInfo.outputPath("phase1-landing.png"), fullPage: true });

  await page.getByRole("link", { name: "Open dashboard" }).click();
  await expect(page.getByRole("heading", { name: "System overview" })).toBeVisible();
  await expect(page.getByText("API connected", { exact: true })).toBeVisible();
  await expect(page.getByRole("table", { name: "Backend module readiness" })).toBeVisible();
  const readiness = page.getByRole("table", { name: "Research readiness by dataset" });
  await expect(readiness.getByRole("row", { name: /Original O-ring images/ })).toContainText("Unavailable");
  expect(await noHorizontalOverflow()).toBe(true);
  expect((await new AxeBuilder({ page }).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({ path: testInfo.outputPath("phase1-dashboard.png"), fullPage: true });

  const navigation = page.getByRole("navigation", { name: "Dashboard modules" });
  for (const name of [
    "Visual Inspection", "Condition Monitoring", "Predictive Maintenance", "Digital Twin",
    "Explainable AI", "Reports", "System Settings",
  ]) {
    const link = navigation.getByRole("link", { name, exact: true });
    await link.click();
    await expect(page.getByRole("heading", { name, exact: true })).toBeVisible();
    await expect(link).toHaveAttribute("aria-current", "page");
  }
  await page.getByRole("navigation", { name: "Breadcrumb" }).getByRole("link", { name: "Overview" }).click();
  await expect(page.getByRole("heading", { name: "System overview" })).toBeVisible();
});
