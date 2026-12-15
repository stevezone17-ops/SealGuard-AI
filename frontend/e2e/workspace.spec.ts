import AxeBuilder from "@axe-core/playwright";
import {expect,test} from "@playwright/test";
import {randomUUID} from "node:crypto";

test("signs in and creates a persistent workspace and asset", async ({page},info)=>{
  test.skip(process.env.SEALGUARD_APPLICATION_MODE!=="postgresql","Requires migrated PostgreSQL");
  test.setTimeout(60000);
  await page.goto("/dashboard");
  await expect(page.getByRole("heading",{name:"Sign in"})).toBeVisible();
  await page.getByRole("link",{name:"Create an account"}).click();
  await expect(page.getByRole("heading",{name:"Create account"})).toBeVisible();
  const email = randomUUID()+"@example.test";
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password",{exact:true}).fill("A test-only long passphrase");
  const registration = page.waitForResponse(response=>response.url().endsWith("/auth/register")
    && response.request().method()==="POST", {timeout:15000});
  await page.getByRole("button",{name:"Create account"}).click();
  expect((await registration).status()).toBe(202);
  await expect(page.getByRole("heading",{name:"Sign in"})).toBeVisible();
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password",{exact:true}).fill("A test-only long passphrase");
  await page.getByRole("button",{name:"Sign in"}).click();
  await expect(page.getByRole("heading",{name:"Workspace operations"})).toBeVisible();
  await page.getByLabel("New workspace name").fill("Hydraulic research");
  await page.getByRole("button",{name:"Create workspace"}).click();
  await page.getByLabel("Asset name").fill("Bench pump");
  await page.getByRole("textbox",{name:"Asset code",exact:true}).fill("hydraulic-001");
  await page.getByRole("button",{name:"Create asset"}).click();
  await expect(page.getByRole("button",{name:"Explore Bench pump"})).toBeVisible();
  await expect(page.locator(".ui-metric").filter({hasText:"Registered assets"}).locator("dd")).toContainText("1");
  await page.screenshot({path:info.outputPath("workspace-fleet.png"),fullPage:true});
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa"]).analyze()).violations).toEqual([]);
  await page.getByRole("button",{name:"Sign out"}).click();
  await expect(page.getByRole("heading",{name:"Sign in"})).toBeVisible();
});
