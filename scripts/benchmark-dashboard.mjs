import {spawn,execFile} from "node:child_process";
import {promisify} from "node:util";
import {mkdir,writeFile,readFile,readdir,stat,open} from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import {gzipSync} from "node:zlib";
import {chromium,devices} from "../frontend/node_modules/playwright/index.mjs";

const exec=promisify(execFile);
const [checkout,tag,webArg,apiArg]=process.argv.slice(2);
if(!checkout||!/^phase[67]$/.test(tag)||!/^\d+$/.test(webArg??"")||!/^\d+$/.test(apiArg??""))throw Error("Usage: node scripts/benchmark-dashboard.mjs CHECKOUT phase6|phase7 WEB_PORT API_PORT");
const root=path.resolve(import.meta.dirname,"..");
const out=path.join(root,"data/phase7-comparison",tag);
await mkdir(out,{recursive:true});
const python=path.join(root,"backend/.venv/Scripts/python.exe");
const apiURL=`http://127.0.0.1:${apiArg}`,webURL=`http://127.0.0.1:${webArg}`;
const env={...process.env,SEALGUARD_DATA_ROOT:path.join(out,"dataset"),SEALGUARD_API_URL:apiURL,
  SEALGUARD_MQTT_ENABLED:"false",SEALGUARD_EMBEDDED_JOB_WORKER:"false",OMP_NUM_THREADS:"1",OPENBLAS_NUM_THREADS:"1",
  PYTHONPATH:checkout+path.delimiter+path.join(checkout,"backend")};
delete env.SEALGUARD_DATABASE_URL;delete env.SEALGUARD_APPLICATION_MODE;
const log=await open(path.join(out,"servers.log"),"w");
const servers=[];
async function ready(url){for(let index=0;index<180;index++){
  try{const response=await fetch(url,{signal:AbortSignal.timeout(1000)});if(response.ok)return;}catch{}
  await new Promise(resolve=>setTimeout(resolve,500));
}throw Error("Server did not become ready: "+url);}
const baselineRevision=tag==="phase6"?(await readFile(path.join(checkout,".baseline-revision"),"utf8")).trim():null;
if(tag==="phase6"&&baselineRevision!=="23dadb733bff0d7cb36b70c5a68c3845a76bdc9f")throw Error("Unexpected baseline revision");
const results={tag,checkout,commit:baselineRevision??(await exec("git",["rev-parse","HEAD"],{cwd:checkout})).stdout.trim(),
  source_changes:tag==="phase6"?["Isolated git archive export of the recorded baseline; generated dependencies/build files only"]:(await exec("git",["status","--porcelain"],{cwd:checkout})).stdout.trim().split("\n").filter(Boolean),
  hardware:{cpu:os.cpus()[0]?.model,logical_cpus:os.cpus().length,total_ram_bytes:os.totalmem(),platform:os.platform(),release:os.release(),node:process.version},
  build:"Next production webpack for both revisions",samples:[],charts:[],notes:["Five sequential navigations per profile; uncontrolled cache/background system load.","Mobile is emulation on the same Windows machine, not a physical handset."]};
let browser;
try{
  servers.push(spawn(python,["-m","uvicorn","app.main:app","--host","127.0.0.1","--port",apiArg],{cwd:path.join(checkout,"backend"),env,windowsHide:true,stdio:["ignore",log.fd,log.fd]}));
  await ready(apiURL+"/health");
  results.dataset_status=await (await fetch(apiURL+"/api/v1/datasets/status")).json();
  servers.push(spawn(process.execPath,[path.join(root,"frontend/node_modules/next/dist/bin/next"),"start","--hostname","127.0.0.1","--port",webArg],{cwd:path.join(checkout,"frontend"),env,windowsHide:true,stdio:["ignore",log.fd,log.fd]}));
  await ready(webURL);
  browser=await chromium.launch({channel:"msedge",headless:true});
  results.browser=browser.version();
  const system=await browser.newBrowserCDPSession();
  for(const profile of ["desktop","mobile"]){
    const context=await browser.newContext(profile==="desktop"?{viewport:{width:1280,height:900}}:{...devices["Pixel 7"]});
    const page=await context.newPage();
    const cdp=await context.newCDPSession(page);await cdp.send("Performance.enable");
    for(let sample=0;sample<5;sample++){
      let requests=0;const count=()=>requests++;page.on("request",count);
      await page.goto(webURL+"/dashboard",{waitUntil:"load",timeout:60000});
      await page.getByRole("heading",{name:"System overview",exact:true}).waitFor({state:"visible"});
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const timing=await page.evaluate(()=>{const navigation=performance.getEntriesByType("navigation")[0];
        const resources=performance.getEntriesByType("resource");return {dcl_ms:navigation.domContentLoadedEventEnd,
          load_ms:navigation.loadEventEnd,transfer_bytes:resources.reduce((sum,item)=>sum+item.transferSize,0)};});
      page.off("request",count);
      const metrics=await cdp.send("Performance.getMetrics");
      const processes=await system.send("SystemInfo.getProcessInfo");
      const memory=JSON.parse((await exec(python,[path.join(root,"scripts/browser-resident-memory.py"),...processes.processInfo.map(item=>String(item.id))],{windowsHide:true})).stdout);
      results.samples.push({profile,sample,...timing,requests,js_heap_bytes:metrics.metrics.find(item=>item.name==="JSHeapUsedSize")?.value??null,browser_rss:memory});
    }
    if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error("Horizontal overview overflow: "+profile);
    await page.screenshot({path:path.join(out,profile+"-overview.png"),fullPage:true});
    await page.goto(webURL+"/dashboard/digital-twin");
    await page.addInitScript(()=>{window.benchmarkTraces=[];window.addEventListener("sealguard:telemetry-rendered",event=>window.benchmarkTraces.push(event.detail));});
    await page.reload();
    await page.request.post(webURL+"/api/iot/simulation",{data:{action:"reset"}});
    const response=await page.request.post(webURL+"/api/iot/simulation",{data:{action:"start",config:{seconds:30,sample_hz:2,scenario:"normal",assets:1}}});
    if(!response.ok())throw Error("Simulation fixture rejected");
    const run=(await response.json()).run_id;
    const interactions=[];
    const rendering=[];
    for(const sensor of ["pressure","fluid_temperature","pressure","fluid_temperature","pressure"]){
      const before=await cdp.send("Performance.getMetrics");
      const started=performance.now();
      await page.getByRole("combobox",{name:"Sensor",exact:true}).selectOption(sensor);
      await page.getByRole("img",{name:new RegExp(sensor+" history")}).waitFor({state:"visible",timeout:30000});
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      interactions.push(performance.now()-started);
      const after=await cdp.send("Performance.getMetrics");
      const metric=(values,name)=>values.metrics.find(item=>item.name===name)?.value??0;
      rendering.push({layout_ms:(metric(after,"LayoutDuration")-metric(before,"LayoutDuration"))*1000,
        style_ms:(metric(after,"RecalcStyleDuration")-metric(before,"RecalcStyleDuration"))*1000,
        script_ms:(metric(after,"ScriptDuration")-metric(before,"ScriptDuration"))*1000});
    }
    const layout=await page.evaluate(()=>{const begin=performance.now();document.querySelector("svg")?.getBoundingClientRect();return performance.now()-begin;});
    const startStatus=await (await page.request.get(webURL+"/api/iot/status")).json();
    const traceStart=await page.evaluate(()=>performance.timeOrigin+performance.now());
    const begin=performance.now();
    await new Promise(resolve=>setTimeout(resolve,10000));
    const elapsed=(performance.now()-begin)/1000;
    const status=await (await page.request.get(webURL+"/api/iot/status")).json();
    const traces=await page.evaluate(({id,since})=>[...new Map(window.benchmarkTraces.filter(trace=>trace.event.run_id===id&&trace.event.sensor_id==="pressure"&&trace.rendered_at_ms>=since)
      .map(trace=>[trace.event.sequence,trace])).values()],{id:run,since:traceStart});
    results.charts.push({profile,sensor_change_to_two_frames_ms:interactions,rendering_counter_deltas:rendering,forced_svg_layout_ms:layout,
      throughput_window_seconds:elapsed,accepted_samples_per_second:(status.counters.accepted-startStatus.counters.accepted)/elapsed,
      distinct_rendered_pressure_events:traces.length,rendered_pressure_events_per_second:traces.length/elapsed,
      conditions:"Actual isolated normal simulator, 2 Hz, one asset. Selected-sensor action includes API refresh and two animation frames; SVG layout probe is not total React rendering CPU time."});
    await page.screenshot({path:path.join(out,profile+"-telemetry.png"),fullPage:true});
    await page.request.post(webURL+"/api/iot/simulation",{data:{action:"reset"}});
    await context.close();
  }
  const chunks=path.join(checkout,"frontend/.next/static/chunks");
  async function files(folder){const entries=await readdir(folder,{withFileTypes:true});return (await Promise.all(entries.map(entry=>entry.isDirectory()?files(path.join(folder,entry.name)):entry.name.endsWith(".js")?[path.join(folder,entry.name)]:[]))).flat();}
  const bundles=await files(chunks);results.bundle={files:bundles.length,raw_bytes:0,gzip_bytes:0};
  for(const file of bundles){results.bundle.raw_bytes+=(await stat(file)).size;results.bundle.gzip_bytes+=gzipSync(await readFile(file)).length;}
  await writeFile(path.join(out,"measurements.json"),JSON.stringify(results,null,2));
  console.log(JSON.stringify({tag,navigations:results.samples.length,chart_profiles:results.charts.length,bundle:results.bundle}));
}finally{
  await browser?.close();
  for(const server of servers.reverse()){if(server.pid)try{await exec("taskkill",["/PID",String(server.pid),"/T","/F"],{windowsHide:true});}catch{}}
  await log.close();
}
