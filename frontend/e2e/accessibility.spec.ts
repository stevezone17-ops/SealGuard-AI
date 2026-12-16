import AxeBuilder from "@axe-core/playwright";
import {expect,test} from "@playwright/test";

test("checks keyboard focus, navigation and reduced motion",async({page},info)=>{
  test.skip(process.env.SEALGUARD_APPLICATION_MODE==="postgresql","Authenticated keyboard checks run in workspace workflow");
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/dashboard");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link",{name:"Skip to content"})).toBeFocused();
  expect(await page.evaluate(()=>getComputedStyle(document.activeElement!).outlineStyle)).not.toBe("none");
  await page.keyboard.press("Enter");
  await expect(page.locator("#main-content")).toBeFocused();
  await page.getByText("Navigate",{exact:true}).focus();
  await page.keyboard.press("Enter");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("searchbox",{name:"Find a module"})).toBeFocused();
  await page.keyboard.type("Live");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link",{name:"Live monitoring",exact:true})).toBeFocused();
  expect(await page.evaluate(()=>matchMedia("(prefers-reduced-motion: reduce)").matches)).toBe(true);
  expect(await page.evaluate(()=>getComputedStyle(document.documentElement).scrollBehavior)).toBe("auto");
  await expect(page.getByRole("dialog")).toHaveCount(0);
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({path:info.outputPath("keyboard-focus.png"),fullPage:true});
});
