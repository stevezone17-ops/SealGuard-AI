import AxeBuilder from "@axe-core/playwright";
import {expect,test} from "@playwright/test";
import {randomUUID} from "node:crypto";
test.use({actionTimeout:15000});

test("signs in and creates a persistent workspace and asset", async ({page},info)=>{
  test.skip(process.env.SEALGUARD_APPLICATION_MODE!=="postgresql","Requires migrated PostgreSQL");
  test.setTimeout(120000);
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
  await page.getByRole("navigation",{name:"Selected workspace modules"}).getByRole("link",{name:"Asset fleet",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Asset fleet",exact:true})).toBeVisible();
  const fleetPath=new URL(page.url()).pathname.replace("/dashboard/","/api/application/");
  await page.evaluate(async path=>{
    for(let index=2;index<=22;index++){
      const response=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({name:`Synthetic fleet ${index}`,external_id:`hydraulic-${String(index).padStart(3,"0")}`})});
      if(!response.ok)throw Error("Synthetic fixture creation failed");
    }
  },fleetPath);
  await page.reload();
  await expect(page.getByText(/22 matching assets/)).toBeVisible();
  await page.getByRole("button",{name:"Next fleet page"}).click();
  await expect(page.getByText(/page 2 of 2/)).toBeVisible();
  await page.getByRole("searchbox",{name:"Server asset search"}).fill("Bench pump");
  await expect(page.getByText(/1 matching assets/)).toBeVisible();
  await page.screenshot({path:info.outputPath("server-fleet.png"),fullPage:true});
  await page.getByRole("link",{name:"Asset details: Bench pump"}).click();
  await expect(page.getByRole("heading",{name:"Latest available readings",exact:true})).toBeVisible();
  await page.getByRole("combobox",{name:"Sensor code",exact:true}).selectOption("pressure");
  await page.getByRole("button",{name:"Configure sensor",exact:true}).click();
  await expect(page.getByRole("status")).toContainText("Sensor configured.");
  await page.getByRole("combobox",{name:"Historical sensor",exact:true}).selectOption({index:1});
  await page.getByLabel("Lower reference bound (bar)").fill("90");
  await page.getByLabel("Upper reference bound (bar)").fill("145");
  await page.getByLabel("Threshold source or rationale").fill("Synthetic visualization reference");
  await page.getByRole("button",{name:"Record reference thresholds"}).click();
  await expect(page.getByRole("status").filter({hasText:"Reference thresholds recorded."})).toBeVisible();
  await page.screenshot({path:info.outputPath("asset-detail.png"),fullPage:true});
  const moduleNav=page.getByRole("navigation",{name:"Authenticated dashboard modules"});
  for(const name of ["Executive overview","Historical telemetry","Digital twin history","Prediction history","Visual inspection history","Alert center","Maintenance work orders","Reports","Background jobs"]){
    await moduleNav.getByRole("link",{name,exact:true}).click();
    await expect(page.getByRole("heading",{level:1,name,exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa"]).analyze()).violations).toEqual([]);
  }
  await moduleNav.getByRole("link",{name:"Maintenance work orders",exact:true}).click();
  await page.getByRole("combobox",{name:"Maintenance asset",exact:true}).selectOption({index:1});
  await page.getByLabel("Work order title",{exact:true}).fill("Scheduled research review");
  await page.getByRole("combobox",{name:"Assignee",exact:true}).selectOption({index:1});
  await page.getByRole("combobox",{name:"Priority",exact:true}).selectOption("high");
  await page.getByLabel("Scheduled date",{exact:true}).fill("2026-12-20T09:00");
  await page.getByLabel("Due date",{exact:true}).fill("2026-12-21T09:00");
  await page.getByLabel("Maintenance notes",{exact:true}).fill("Synthetic browser workflow fixture");
  await page.getByRole("button",{name:"Save work order",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Operational work orders",exact:true})).toBeFocused();
  await page.getByRole("button",{name:"Edit Scheduled research review",exact:true}).click();
  await expect(page.getByLabel("Work order title",{exact:true})).toBeFocused();
  await page.getByRole("combobox",{name:"Priority",exact:true}).selectOption("urgent");
  await page.getByRole("combobox",{name:"Requested status",exact:true}).selectOption("in_progress");
  await page.getByRole("button",{name:"Save work order",exact:true}).click();
  await expect(page.getByRole("row").filter({hasText:"Scheduled research review"})).toContainText("in_progress");
  await page.getByRole("button",{name:"Edit Scheduled research review",exact:true}).click();
  await page.getByRole("combobox",{name:"Requested status",exact:true}).selectOption("closed");
  await page.getByLabel("Completion information",{exact:true}).fill("Research administration test completed");
  await page.getByRole("button",{name:"Save work order",exact:true}).click();
  await expect(page.getByRole("row").filter({hasText:"Scheduled research review"})).toContainText("closed");
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa"]).analyze()).violations).toEqual([]);
  await page.screenshot({path:info.outputPath("operational-maintenance.png"),fullPage:true});
  await moduleNav.getByRole("link",{name:"Workspaces and account",exact:true}).click();
  await expect(page.getByRole("button",{name:"Explore Bench pump"})).toBeVisible();
  await page.getByRole("button",{name:"Explore Bench pump"}).click();
  await page.getByRole("button",{name:"Work orders",exact:true}).click();
  await page.getByLabel("Work order title").fill("Inspect bench pump");
  await page.getByRole("button",{name:"Create work order",exact:true}).click();
  await expect(page.getByText("Inspect bench pump",{exact:true})).toBeVisible();
  await page.getByRole("button",{name:"Start",exact:true}).click();
  await expect(page.getByRole("cell",{name:"in_progress",exact:true})).toBeVisible();
  await page.getByRole("button",{name:"Close",exact:true}).click();
  await expect(page.getByRole("cell",{name:"closed",exact:true})).toBeVisible();
  await page.screenshot({path:info.outputPath("maintenance-workspace.png"),fullPage:true});
  await page.getByRole("button",{name:"Jobs",exact:true}).click();
  const enqueued=page.waitForResponse(response=>response.url().endsWith("/jobs")&&response.request().method()==="POST");
  await page.getByRole("button",{name:"Queue workspace report"}).click();
  const accepted=await enqueued;expect(accepted.status()).toBe(202);
  const queuedId=(await accepted.json()).id;
  const job=page.getByRole("row").filter({hasText:queuedId});
  await expect(job).toBeVisible();
  const cancel=job.getByRole("button",{name:"Cancel queued job"});
  if(await cancel.count()){
    const canceled=page.waitForResponse(response=>response.url().endsWith("/"+queuedId+"/cancel")&&response.request().method()==="POST");
    await cancel.click();expect([200,404]).toContain((await canceled).status());
  }
  await expect.poll(async()=>{
    await page.getByRole("button",{name:"Refresh job status"}).click();
    return (await job.locator("td").nth(2).textContent())??"";
  },{timeout:10000}).toMatch(/^(succeeded|cancelled)/);
  const snapshot=JSON.parse((await job.locator("pre").textContent())!);
  if(snapshot.state==="succeeded")expect(snapshot.result).toMatchObject({assets:22,telemetry:0,work_orders:2});
  const exported=page.waitForEvent("download");
  await page.getByRole("button",{name:"Export visible CSV"}).click();
  expect((await exported).suggestedFilename()).toContain("bounded-page.csv");
  await page.screenshot({path:info.outputPath("reports-workspace.png"),fullPage:true});
  expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa"]).analyze()).violations).toEqual([]);
  await page.getByRole("button",{name:"Sign out"}).click();
  await expect(page.getByRole("heading",{name:"Sign in"})).toBeVisible();
});
