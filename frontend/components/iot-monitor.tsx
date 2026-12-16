"use client";

import { useEffect, useRef, useState } from "react";
import {SensorChart} from "./sensor-chart";
import {HydraulicSchematic} from "./hydraulic-schematic";

type Reading = {event: {asset_id:string; sensor_id:string; value:number|null; unit:string;
  event_time:string; provenance:string; sequence:number; run_id:string}, ingested_at:string;
  streamed_at?:string};
type Alert = {id:string; asset_id:string; explanation:string; severity:string; acknowledged:boolean;
  resolved_at:string|null; event_time:string; value:number|null; unit:string};
type Status = {transport:string; connected:boolean; counters:Record<string,number>; mean_ingestion_ms:number|null};
const scenarios = ["normal","leakage","pressure","overheating","vibration","pump_degradation",
  "sensor_malfunction","communication_loss","combined"];
const sensors = ["pressure","fluid_temperature","ambient_temperature","flow","speed","current",
  "vibration","power","leakage_proxy"];
const componentSensors: Record<string,string[]> = {Pump:["flow","speed","current","vibration","power"],
  Valve:["pressure"], Cooler:["fluid_temperature"], Seal:["leakage_proxy"]};

async function read<T>(path:string, signal?:AbortSignal):Promise<T> {
  const response = await fetch("/api/iot/" + path, {signal});
  if (!response.ok) throw Error("Telemetry request failed");
  return response.json();
}

export function IotMonitor() {
  const [records, setRecords] = useState<Reading[]>([]);
  const [history, setHistory] = useState<Reading[]>([]);
  const [status, setStatus] = useState<Status>();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [connected, setConnected] = useState(false);
  const [asset, setAsset] = useState("hydraulic-001");
  const [sensor, setSensor] = useState("pressure");
  const [comparison,setComparison] = useState("");
  const [comparisonHistory,setComparisonHistory] = useState<Reading[]>([]);
  const [minutes, setMinutes] = useState(5);
  const [paused, setPaused] = useState(false);
  const [component, setComponent] = useState("Pump");
  const [scenario, setScenario] = useState("normal");
  const [severity, setSeverity] = useState(0.7);
  const [speed, setSpeed] = useState(1);
  const [state, setState] = useState("idle");
  const [twin, setTwin] = useState<{state:string; health_index:number|null}>();
  const [message, setMessage] = useState("");
  const [now, setNow] = useState(0);
  const [timeline,setTimeline] = useState<{time:string;text:string}[]>([]);
  const [throughput,setThroughput] = useState<number|null>(null);
  const previousCount=useRef<{time:number;count:number}|null>(null);
  const [streamRate,setStreamRate]=useState<number|null>(null);
  const streamWindow=useRef<{time:number;keys:Set<string>}>({time:0,keys:new Set()});
  const streamSeen=useRef(new Set<string>());

  useEffect(() => {
    const stream = new EventSource("/api/iot/stream");
    stream.onmessage = e => {
      const incoming=JSON.parse(e.data) as Reading[];
      setRecords(incoming.slice(0,1000));
      const now=performance.now();
      const window=streamWindow.current;
      if(!window.time)window.time=now;
      incoming.forEach(item=>{const key=`${item.event.run_id}/${item.event.asset_id}/${item.event.sensor_id}/${item.event.sequence}`;
        if(!streamSeen.current.has(key)){window.keys.add(key);streamSeen.current.add(key);
          if(streamSeen.current.size>4000)streamSeen.current.delete(streamSeen.current.values().next().value!);}});
      if(now-window.time>=1000){setStreamRate(window.keys.size*1000/(now-window.time));streamWindow.current={time:now,keys:new Set()};}
      setConnected(true);
    };
    stream.onerror = () => setConnected(false);
    return () => stream.close();
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    async function refresh() {
      setNow(Date.now());
      try {
        const [health, simulation, events] = await Promise.all([
          read<Status>("status",controller.signal),
          read<{state:string}>("simulation",controller.signal),
          read<{alerts:Alert[]}>("alerts",controller.signal),
        ]);
        const observedAt=Date.now();
        const previous=previousCount.current;
        const count=health.counters.accepted;
        setThroughput(previous&&count>=previous.count&&observedAt>previous.time?
          (count-previous.count)*1000/(observedAt-previous.time):null);
        previousCount.current={time:observedAt,count};
        setStatus(health); setState(simulation.state); setAlerts(events.alerts);
        const snapshot = await read<{twin:{state:string;health_index:number|null}}>(
          "assets/" + asset, controller.signal).catch(() => undefined);
        if (!controller.signal.aborted) setTwin(snapshot?.twin);
        if (!paused) {
          const series = await read<{events:Reading[]}>(
            `assets/${asset}/telemetry?sensor=${sensor}&minutes=${minutes}&limit=200`,controller.signal);
          setHistory(series.events);
          if(comparison){
            const other=await read<{events:Reading[]}>(
              `assets/${asset}/telemetry?sensor=${comparison}&minutes=${minutes}&limit=200`,controller.signal);
            setComparisonHistory(other.events);
          }
        }
      } catch {
        if (!controller.signal.aborted) setMessage("Telemetry refresh failed.");
      }
    }
    void refresh();
    const timer = setInterval(refresh, 2000);
    return () => { controller.abort(); clearInterval(timer); };
  }, [asset,sensor,comparison,minutes,paused]);

  async function act(action:string, alert?:string) {
    try {
      const response = await fetch("/api/iot/" + (alert ? `alerts/${alert}/acknowledge` : "simulation"), {
        method:"POST", headers:{"Content-Type":"application/json"},
        body: alert ? undefined : JSON.stringify({action,scenario,speed,
          config:{scenario,severity,assets:Number(asset.slice(-3)) || 1}}),
      });
      if (!response.ok) throw Error();
      setMessage("");
      const result = await response.json();
      if (alert) setAlerts(previous => previous.map(item => item.id === alert ? result : item));
      else {
        setState(result.state);
        setTimeline(previous=>[{time:new Date().toISOString(),text:`${action} · ${scenario} · ${asset}`},...previous].slice(0,50));
      }
    } catch { setMessage("The requested action is unavailable."); }
  }
  const selected = records.filter(item => item.event.asset_id === asset);
  const newest = selected.find(item => item.event.sensor_id === sensor)?.event;
  const tracedReading = selected.find(item => item.event.sensor_id === sensor);
  useEffect(() => {
    if (!tracedReading?.streamed_at) return;
    let secondFrame = 0;
    const firstFrame = requestAnimationFrame(() => {
      secondFrame = requestAnimationFrame(() => window.dispatchEvent(new CustomEvent(
        "sealguard:telemetry-rendered", {detail: {
          ...tracedReading, rendered_at_ms: performance.timeOrigin + performance.now(),
        }},
      )));
    });
    return () => { cancelAnimationFrame(firstFrame); cancelAnimationFrame(secondFrame); };
  }, [tracedReading]);
  const series = history.filter(item => item.event.sensor_id === sensor && item.event.asset_id === asset);
  const values = series.flatMap(item => item.event.value === null ? [] : [item.event.value]);
  const stale = newest && now > Date.parse(newest.event_time) + 5000;
  const knownAssets = [...new Set([asset,"hydraulic-001","hydraulic-002","hydraulic-003",
    ...records.map(item => item.event.asset_id)])].sort();
  return <div className="iot-workspace">
    <section className="panel iot-pane" aria-label="Telemetry status">
      <p>{newest?.provenance === "uci_hydraulic_replay" ? "HISTORICAL BENCHMARK REPLAY" : "SIMULATED TELEMETRY"}</p>
      <dl><dt>Live stream</dt><dd>{connected ? "Connected" : "Connecting or reconnecting"}</dd>
        <dt>Transport</dt><dd>{status ? `${status.transport} · ${status.connected ? "connected" : "offline"}` : "Unavailable"}</dd>
        <dt>Accepted samples</dt><dd>{status?.counters.accepted ?? 0}</dd>
        <dt>Observed ingestion rate</dt><dd>{throughput===null?"Unavailable":throughput.toFixed(1)+" samples/s"}</dd>
        <dt>Distinct streamed observations</dt><dd>{!connected?"Stream offline":streamRate===null?"Collecting":streamRate.toFixed(1)+" samples/s (unique event identities per stream window)"}</dd>
        <dt>Mean ingestion latency</dt><dd>{status?.mean_ingestion_ms?.toFixed(1) ?? "—"} ms</dd>
        <dt>Research state</dt><dd>{twin?.state ?? "Insufficient data"}</dd>
        <dt>Health index</dt><dd>{twin?.health_index?.toFixed(2) ?? "Unavailable"}</dd></dl>
      <p>MODEL UNAVAILABLE for synthetic input</p>
    </section>
    <section className="panel iot-pane" aria-label="Simulation controls">
      <h2>Simulation controls</h2>
      <p>SIMULATION CONTROLS — NOT PHYSICAL EQUIPMENT CONTROLS</p>
      <label>Asset <select value={asset} onChange={e => setAsset(e.target.value)}>
        {knownAssets.map(id => <option key={id}>{id}</option>)}</select></label>
      <label>Scenario <select value={scenario} onChange={e => setScenario(e.target.value)}>
        {scenarios.map(name => <option key={name}>{name}</option>)}</select></label>
      <label>Severity <input type="range" min="0" max="1" step=".1" value={severity}
        onChange={e => setSeverity(+e.target.value)}/></label>
      <label>Speed <select value={speed} onChange={e => setSpeed(+e.target.value)}>
        {[0.5,1,2,4].map(value => <option key={value}>{value}</option>)}</select></label>
      <p>Simulation state · {state}</p>
      <div className="iot-actions">{["start","pause","resume","stop","reset","inject"].map(action =>
        <button type="button" key={action} onClick={() => void act(action)}>{action}</button>)}</div>
      <p role="status">{message}</p>
    </section>
    <section className="panel iot-pane" aria-label="Sensor explorer">
      <h2>Sensor explorer</h2>
      <label>Sensor <select value={sensor} onChange={e => setSensor(e.target.value)}>
        {sensors.map(name => <option key={name}>{name}</option>)}</select></label>
      <label>Window <select value={minutes} onChange={e => setMinutes(+e.target.value)}>
        {[1,5,15,60].map(value => <option value={value} key={value}>{value} min</option>)}</select></label>
      <button type="button" onClick={() => setPaused(!paused)}>{paused ? "Resume chart" : "Pause chart"}</button>
      <p>{newest?.value ?? "Missing measurement"} {newest?.unit} {stale ? "· STALE DATA" : ""}</p>
      <p>{series.length - values.length} missing samples</p>
      <SensorChart key={asset+sensor} maxGapMs={5000} label={`${sensor} history`} unit={newest?.unit??series.at(-1)?.event.unit??""}
        events={alerts.filter(alert=>alert.asset_id===asset).map(alert=>({time:alert.event_time,label:alert.explanation}))}
        points={series.map(item=>({time:item.event.event_time,value:item.event.value}))}/>
      <label>Compare sensor<select value={comparison} onChange={e=>setComparison(e.target.value)}>
        <option value="">None</option>{sensors.filter(name=>name!==sensor).map(name=><option key={name}>{name}</option>)}
      </select></label>
      {comparison&&<SensorChart key={asset+comparison} maxGapMs={5000} label={`${comparison} comparison`}
        unit={selected.find(item=>item.event.sensor_id===comparison)?.event.unit??comparisonHistory.at(-1)?.event.unit??""}
        points={comparisonHistory.filter(item=>item.event.asset_id===asset&&item.event.sensor_id===comparison)
          .map(item=>({time:item.event.event_time,value:item.event.value}))}/>}
    </section>
    <section className="panel iot-pane" aria-label="Hydraulic schematic">
      <h2>Simulated hydraulic circuit</h2>
      <HydraulicSchematic selected={component} onSelect={setComponent}/>
      <h3>{component}</h3>
      <p>Associated asset: {asset} · Asset condition: {twin?.state??"Insufficient data"}</p>
      <p>Condition is asset-level. Component-specific fault attribution is unavailable.</p>
      <ul>{selected.filter(item => componentSensors[component]?.includes(item.event.sensor_id)).map(({event}) =>
        <li key={event.sensor_id}>{event.sensor_id} · {event.value ?? "Missing"} {event.unit}
          <time> · {event.event_time}</time>{now>Date.parse(event.event_time)+5000?" · STALE":""}</li>)}</ul>
      {!componentSensors[component]&&<p>No modeled sensor association for this component.</p>}
      <details><summary>Recorded asset alerts</summary><ul>{alerts.filter(alert=>alert.asset_id===asset).slice(0,25)
        .map(alert=><li key={alert.id}>{alert.event_time} · {alert.explanation}</li>)}</ul></details>
      <details><summary>Session simulation timeline</summary><p>Successful controls in this browser session; not persisted operating history.</p>
        <ol>{timeline.map((event,index)=><li key={index}><time>{event.time}</time> · {event.text}</li>)}</ol></details>
    </section>
    <section className="panel iot-pane" aria-label="Alert history">
      <h2>Alert history</h2>
      {!alerts.length && <p>No alerts recorded.</p>}
      <ul>{alerts.slice(0,25).map(alert => <li key={alert.id}>
        <p>{alert.severity} · {alert.asset_id} · {alert.resolved_at ? "Resolved" : "Active"}</p>
        <p>{alert.explanation} {alert.value ?? "Missing"} {alert.unit}</p><time>{alert.event_time}</time>
        <button type="button" disabled={alert.acknowledged} onClick={() => void act("",alert.id)}>
          {alert.acknowledged ? "Acknowledged" : "Acknowledge"}</button>
      </li>)}</ul>
    </section>
  </div>;
}
