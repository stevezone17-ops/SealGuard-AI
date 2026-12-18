import AxeBuilder from "@axe-core/playwright";
import {expect,test} from "@playwright/test";
import {writeFileSync} from "node:fs";
import {execFileSync} from "node:child_process";
import {randomUUID} from "node:crypto";
test("reviews diagnostic recommendation and notification in isolated workspace",async({page},info)=>{
 test.skip(process.env.SEALGUARD_APPLICATION_MODE!=="postgresql","Requires PostgreSQL");test.setTimeout(120000);
 const email=randomUUID()+"@example.test",password="phase8 browser-only long passphrase";
 await page.goto("/account/register");await page.getByLabel("Email",{exact:true}).fill(email);await page.getByLabel("Password",{exact:true}).fill(password);await page.getByLabel("Confirm password",{exact:true}).fill(password);await page.getByRole("button",{name:"Create account",exact:true}).click();await expect(page.getByRole("heading",{name:"Welcome back"})).toBeVisible();
 await page.getByLabel("Email",{exact:true}).fill(email);await page.getByLabel("Password",{exact:true}).fill(password);await page.getByRole("button",{name:"Sign in",exact:true}).click();await page.getByLabel("New workspace name").fill("Phase8 browser fixture");await page.getByRole("button",{name:"Create workspace",exact:true}).click();await page.getByLabel("Asset name",{exact:true}).fill("Evidence pump");await page.getByRole("textbox",{name:"Asset code",exact:true}).fill("hydraulic-001");await page.getByRole("button",{name:"Create asset",exact:true}).click();await expect(page.getByRole("button",{name:"Explore Evidence pump"})).toBeVisible();
 await page.getByRole("link",{name:"Explainable intelligence",exact:true}).click();await expect(page.getByRole("heading",{name:"Engineering evidence workspace"})).toBeVisible();
 if(process.env.SEALGUARD_PHASE8_REAL_MODEL==="1"){
 // Warm the actual backend artifact in a separate fixture workspace. This avoids
 // counting optional scientific-library cold imports as frontend rendering time.
 const apiOrigin=`http://127.0.0.1:${process.env.SEALGUARD_TEST_API_PORT??8100}`;
 const warm=await page.request.post(apiOrigin+"/api/v1/workspaces",{data:{name:"Isolated model warmup fixture"}});expect(warm.ok()).toBe(true);
 const warmId=(await warm.json()).id;
 const warmResponse=await page.request.post(apiOrigin+`/api/v1/workspaces/${warmId}/predict/ai4i`,{timeout:60000,data:{product_type:"L",air_temperature_k:298,process_temperature_k:308,rotational_speed_rpm:1500,torque_nm:40,tool_wear_min:10}});expect(warmResponse.ok()).toBe(true);

 await page.getByText("Generate AI4I benchmark prediction",{exact:true}).click();await page.getByRole("button",{name:"Generate benchmark prediction"}).click();await expect(page.getByRole("button",{name:/^Explain prediction/})).toBeVisible({timeout:20000});await page.getByRole("button",{name:/^Explain prediction/}).click();await expect(page.getByRole("heading",{name:"Feature contributions"})).toBeVisible();await expect(page.getByRole("table",{name:"Individual explanation in raw-margin units"})).toBeVisible();
 const started=performance.now();await page.getByRole("button",{name:"View validation global explanation"}).click();await expect(page.getByLabel("Development example")).toBeVisible();await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));const globalMs=performance.now()-started;
 const interactions=[];for(let index=0;index<5;index++){const tick=performance.now();await page.getByLabel("Dependence feature").selectOption({index:index%3});await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));interactions.push(performance.now()-tick);}
 writeFileSync(info.outputPath("browser-timing.json"),JSON.stringify({global_request_to_two_frames_ms:globalMs,chart_automation_to_two_frames_ms:interactions,scope:"Playwright action + HTTP where applicable + DOM/two RAF; not isolated React CPU"},null,2));await page.screenshot({path:info.outputPath("phase8-explanations.png"),fullPage:true});

 }
 await page.getByRole("combobox",{name:"Maintenance asset",exact:true}).selectOption({index:1});await page.getByRole("button",{name:"Generate diagnostic evidence"}).click();await expect(page.getByRole("button",{name:"Request human recommendation review"})).toBeVisible();await page.getByRole("button",{name:"Request human recommendation review"}).click();await page.getByRole("button",{name:/^Review .*pending$/}).click();await page.getByLabel("Reviewer notes").fill("Check data availability; not physical maintenance");await page.getByRole("button",{name:"Record review"}).click();await expect(page.getByRole("button",{name:"Create authorized work order"})).toBeEnabled();await page.getByRole("button",{name:"Create authorized work order"}).click();await expect(page.getByRole("status").filter({hasText:"Request completed"})).toContainText("Request completed");await page.getByRole("button",{name:/^Open recommendation/}).click();
 if(process.env.SEALGUARD_PHASE8_SEED_ALERT==="1"){
 const workspace=new URL(page.url()).pathname.split("/")[3];const asset=await page.getByRole("combobox",{name:"Maintenance asset",exact:true}).inputValue();
 execFileSync(process.env.SEALGUARD_TEST_PYTHON??"python",["-c","import os,sys;from uuid import UUID;from sqlalchemy import create_engine;from app.core.schema import alerts;e=create_engine(os.environ['SEALGUARD_DATABASE_URL']);c=e.connect();t=c.begin();c.execute(alerts.insert().values(workspace_id=UUID(sys.argv[1]),asset_id=UUID(sys.argv[2]),rule='pressure',state='open',evidence={'value':160,'fixture':True}));t.commit();c.close();e.dispose()",workspace,asset],{cwd:"../backend"});
 await page.reload();await page.locator("summary").filter({hasText:/^pressure/}).click();
 await page.getByLabel("Investigation or resolution notes").fill("Review synthetic evidence; not physical diagnosis");await page.getByRole("button",{name:"Save investigation"}).click();await expect(page.getByRole("status").filter({hasText:"Investigation saved"})).toBeVisible();
 await page.getByLabel("Investigation action").selectOption("resolved");await page.getByLabel("Investigation or resolution notes").fill("Resolved after qualified fixture review");await page.getByRole("button",{name:"Save investigation"}).click();await expect(page.getByText("Current state: resolved",{exact:true})).toBeVisible();await expect(page.locator("summary").filter({hasText:/^pressure.*informational/})).toBeVisible();
 }
 expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21aa","wcag22aa"]).analyze()).violations).toEqual([]);expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);await page.screenshot({path:info.outputPath("phase8-intelligence.png"),fullPage:true});
});

