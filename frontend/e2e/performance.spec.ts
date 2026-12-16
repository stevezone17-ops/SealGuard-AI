import {expect,test} from "@playwright/test";
import {writeFile} from "node:fs/promises";

test("measures production navigation and responsive keyboard behavior",async({page,context},info)=>{
  const samples=[];
  for(let index=0;index<5;index++){
    let requests=0;
    const count=()=>requests++;
    page.on("request",count);
    await page.goto("/dashboard",{waitUntil:"load"});
    await expect(page.getByRole("heading",{name:"System overview",exact:true})).toBeVisible();
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    const timing=await page.evaluate(()=>{
      const navigation=performance.getEntriesByType("navigation")[0] as PerformanceNavigationTiming;
      const resources=performance.getEntriesByType("resource") as PerformanceResourceTiming[];
      return {dom_content_loaded_ms:navigation.domContentLoadedEventEnd,load_ms:navigation.loadEventEnd,
        transfer_bytes:resources.reduce((sum,row)=>sum+row.transferSize,0),resources:resources.length};
    });
    page.off("request",count);samples.push({...timing,requests});
  }
  const cdp=await context.newCDPSession(page);
  await cdp.send("Performance.enable");
  const metrics=await cdp.send("Performance.getMetrics");
  const heap=metrics.metrics.find((metric:{name:string})=>metric.name==="JSHeapUsedSize")?.value;
  for(const width of [360,768,1280,1920]){
    await page.setViewportSize({width,height:900});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    await page.screenshot({path:info.outputPath(`overview-${width}.png`),fullPage:true});
  }
  await page.goto("/dashboard");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link",{name:"Skip to content"})).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("#main-content")).toBeFocused();
  await writeFile(info.outputPath("production-performance.json"),JSON.stringify({
    browser:info.project.name,samples,js_heap_used_bytes:heap??null,
    conditions:"Local production Next server, same-machine API, five sequential navigations captured after load and two animation frames; cache state uncontrolled; CDP heap is current JS heap, not total browser memory."
  },null,2));
});
