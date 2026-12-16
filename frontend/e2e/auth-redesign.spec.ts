import AxeBuilder from "@axe-core/playwright";
import {expect,test} from "@playwright/test";
test.setTimeout(120000);
import {randomUUID} from "node:crypto";
test("authentication responsive and accessible presentation",async({page},info)=>{
 for(const mode of ["login","register"]){for(const width of [1920,1440,1280,1024,768,390,360]){
 await page.setViewportSize({width,height:1000});await page.goto("/account/"+mode);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);
 await page.screenshot({path:`../docs/assets/auth-redesign/after-${mode}-${width}-${info.project.name}.png`,fullPage:true});
 }
 await page.getByLabel("Password",{exact:true}).fill("A test-only long passphrase");await page.getByRole("button",{name:"Show password",exact:true}).click();await expect(page.getByLabel("Password",{exact:true})).toHaveAttribute("type","text");await page.getByRole("button",{name:"Hide password",exact:true}).click();
 await page.emulateMedia({reducedMotion:"reduce"});
 for(const width of [720,360]){await page.setViewportSize({width,height:500});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);}
 }
});
test("registration validation, protected routes and invalid credentials",async({page})=>{
 test.skip(process.env.SEALGUARD_APPLICATION_MODE!=="postgresql","Requires PostgreSQL");
 await page.goto("/dashboard");await expect(page.getByRole("heading",{name:"Welcome back"})).toBeVisible();
 await page.getByLabel("Email",{exact:true}).fill(randomUUID()+"@example.test");await page.getByLabel("Password",{exact:true}).fill("A test-only long passphrase");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("status")).toContainText("Email or password is incorrect");
 await page.goto("/account/register");await page.getByLabel("Email",{exact:true}).fill(randomUUID()+"@example.test");await page.getByLabel("Password",{exact:true}).fill("A test-only long passphrase");await page.getByLabel("Confirm password",{exact:true}).fill("A mismatching long password");await page.getByRole("button",{name:"Create account",exact:true}).click();await expect(page.getByRole("status")).toContainText("Passwords do not match");await expect(page.getByLabel("Confirm password",{exact:true})).toBeFocused();
});

test("neutral duplicate registration and loading state",async({page})=>{
 test.skip(process.env.SEALGUARD_APPLICATION_MODE!=="postgresql","Requires PostgreSQL");
 const email=randomUUID()+"@example.test",password="A test-only long passphrase";
 for(let attempt=0;attempt<2;attempt++){
 await page.goto("/account/register");await page.getByLabel("Email",{exact:true}).fill(email);await page.getByLabel("Password",{exact:true}).fill(password);await page.getByLabel("Confirm password",{exact:true}).fill(password);
 const response=page.waitForResponse(r=>r.url().endsWith("/auth/register")&&r.request().method()==="POST");await page.getByRole("button",{name:"Create account",exact:true}).click();expect((await response).status()).toBe(202);await expect(page.getByRole("heading",{name:"Welcome back"})).toBeVisible();
 }
 await page.route("**/auth/login",async route=>{await new Promise(resolve=>setTimeout(resolve,700));await route.fulfill({status:401,contentType:"application/json",body:"{}"});});
 await page.getByLabel("Email",{exact:true}).fill(email);await page.getByLabel("Password",{exact:true}).fill(password);await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Please wait…"})).toBeDisabled();await expect(page.getByRole("status")).toContainText("Email or password is incorrect");
});
