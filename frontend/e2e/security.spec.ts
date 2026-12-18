import { expect, test } from "@playwright/test";

test("production responses enforce browser security policy", async ({ page }) => {
  const response = await page.goto("/account/login");
  expect(response?.headers()["content-security-policy"]).toContain("frame-ancestors 'none'");
  expect(response?.headers()["content-security-policy"]).toContain("object-src 'none'");
  expect(response?.headers()["x-content-type-options"]).toBe("nosniff");
  expect(response?.headers()["x-frame-options"]).toBe("DENY");
  expect(response?.headers()["x-powered-by"]).toBeUndefined();
  await expect(page.getByRole("heading", { name: "Welcome back" })).toBeVisible();
});

test("temporary sign-in service failure remains recoverable", async ({ page }) => {
  await page.goto("/account/login");
  await page.route("**/auth/login", route => route.fulfill({
    status: 503, contentType: "application/json", body: "{}",
  }));
  await page.getByLabel("Email", { exact: true }).fill("failure@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic long passphrase");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("status")).not.toBeEmpty();
  await expect(page.getByRole("button", { name: "Sign in", exact: true })).toBeEnabled();
});
