"use client";
import {useEffect,useState,type FormEvent} from "react";
import {useApplicationRequest} from "../lib/application-client";
import type {Row} from "./workspace-records";
import {DataTable,EmptyState} from "./industrial-ui";
import {SensorChart,type ThresholdVersion} from "./sensor-chart";
import {ThresholdEditor} from "./threshold-editor";

function Records({title,rows}:{title:string;rows:Row[]}){
  return <section><h3>{title}</h3>{rows.length?<ul>{rows.map(row=><li key={String(row.id)}>
    <details><summary>{String(row.name??row.code??row.title??row.rule??row.id)} · {String(row.created_at??"")}</summary><pre>{JSON.stringify(row,null,2)}</pre></details>
  </li>)}</ul>:<EmptyState title={"No associated "+title.toLowerCase()+" recorded"}/>}</section>;
}
export function AssetDetail({workspace,asset,role}:{workspace:string;asset:string;role:string}){
  const api=useApplicationRequest();
  const base=`workspaces/${workspace}/assets/${asset}`;
  const [data,setData]=useState<Row>();
  const [revision,setRevision]=useState(0);
  const [sensor,setSensor]=useState("");
  const [events,setEvents]=useState<Row[]>([]);
  const [comparison,setComparison]=useState("");
  const [comparisonEvents,setComparisonEvents]=useState<Row[]>([]);
  const [from,setFrom]=useState(""),[through,setThrough]=useState("");
  const [thresholds,setThresholds]=useState<ThresholdVersion[]>([]);
  const [message,setMessage]=useState("");
  useEffect(()=>{let active=true;api(base+"/overview").then(result=>{if(active)setData(result);})
    .catch(()=>{if(active)setMessage("Asset detail unavailable or access denied.");});return()=>{active=false;};},[base,revision,api]);
  useEffect(()=>{
    let active=true;
    const range=new URLSearchParams({limit:"200"});
    if(from)range.set("after",new Date(from).toISOString());
    if(through)range.set("before",new Date(through).toISOString());
    if(sensor)void Promise.all([api(base+"/telemetry?sensor_id="+encodeURIComponent(sensor)+"&"+range),
      comparison?api(base+"/telemetry?sensor_id="+encodeURIComponent(comparison)+"&"+range):Promise.resolve({events:[]})]).then(([result,other])=>{
      if(active){setEvents((result.events as Row[]).toSorted((a,b)=>String(a.event_time).localeCompare(String(b.event_time))));
        setComparisonEvents((other.events as Row[]).toSorted((a,b)=>String(a.event_time).localeCompare(String(b.event_time))));}
    }).catch(()=>{if(active)setMessage("Telemetry unavailable.");});
    return()=>{active=false;};
  },[base,sensor,comparison,from,through,revision,api]);
  async function configure(event:FormEvent<HTMLFormElement>){
    event.preventDefault();const form=event.currentTarget;
    try{await api(base+"/sensors","POST",Object.fromEntries(new FormData(form)));setRevision(value=>value+1);setMessage("Sensor configured.");}
    catch{setMessage("Sensor configuration rejected; it may already exist.");}
  }
  const metadata=data?.asset as Row|undefined;
  const sensors=(data?.sensors??[]) as Row[];
  const selected=sensors.find(row=>row.id===sensor);
  return <section className="panel iot-pane"><p role="status">{message}</p>
    {!data?<EmptyState title={message||"Loading asset records"}/>:<>
      <h2>{String(metadata?.name)} · {String(metadata?.external_id)}</h2>
      <p className="technical">Asset {asset} · recorded {String(metadata?.created_at)}</p>
      <p>Histories are capped at {String(data.history_limit)} records per source. Unassociated inference records remain in workspace history.</p>
      <Records title="Component information" rows={data.components as Row[]}/>
      <Records title="Sensor configuration" rows={sensors}/>
      {["owner","admin","engineer"].includes(role)&&<form onSubmit={e=>void configure(e)} className="account-fields">
        <label>Sensor code<select name="code">{["pressure","flow","fluid_temperature","ambient_temperature","speed","current","power","vibration","leakage_proxy"].map(code=><option key={code}>{code}</option>)}</select></label>
        <button>Configure sensor</button></form>}
      <h3>Latest available readings</h3>
      <DataTable caption="Latest stored sensor measurements" headers={["Sensor","Value","Unit","Recorded time","Quality","Provenance"]}>
        {(data.readings as Row[]).map(row=><tr key={String(row.sensor_id)}><th scope="row">{String(sensors.find(item=>item.id===row.sensor_id)?.code??row.sensor_id)}</th>
          <td>{row.value===null?"Missing":String(row.value)}</td><td>{String(row.unit)}</td><td><time>{String(row.event_time)}</time></td><td>{String(row.quality)}</td><td>{String(row.provenance)}</td></tr>)}
      </DataTable>
      <label>Historical sensor<select value={sensor} onChange={e=>{setEvents([]);setThresholds([]);setComparison("");setComparisonEvents([]);setSensor(e.target.value);}}><option value="">Choose sensor</option>{sensors.map(row=><option key={String(row.id)} value={String(row.id)}>{String(row.code)}</option>)}</select></label>
      <label>History from (local)<input type="datetime-local" value={from} onChange={e=>setFrom(e.target.value)}/></label>
      <label>History through (local)<input type="datetime-local" value={through} onChange={e=>setThrough(e.target.value)}/></label>
      {sensor&&<><ThresholdEditor key={sensor} workspace={workspace} asset={asset} sensor={sensor} unit={String(selected?.unit??"")}
        configure={["owner","admin","engineer"].includes(role)} onChange={setThresholds}/>
        <SensorChart key={asset+sensor} thresholds={thresholds} maxGapMs={Math.max(5000,3000/Number(events.at(-1)?.sample_hz??1))} points={events.map(row=>({time:String(row.event_time),value:typeof row.value==="number"?row.value:null}))} unit={String(selected?.unit??"")} label="Stored telemetry history"/>
        <label>Compare stored sensor<select value={comparison} onChange={e=>{setComparisonEvents([]);setComparison(e.target.value);}}><option value="">None</option>
          {sensors.filter(row=>row.id!==sensor).map(row=><option key={String(row.id)} value={String(row.id)}>{String(row.code)}</option>)}</select></label>
        {comparison&&<SensorChart key={comparison} label="Stored telemetry comparison" unit={String(sensors.find(row=>row.id===comparison)?.unit??"")}
          points={comparisonEvents.map(row=>({time:String(row.event_time),value:typeof row.value==="number"?row.value:null}))}/>}
      </>}
      {([ ["Digital twin snapshots","snapshots"],["Alert history","alerts"],["Maintenance history","orders"],["Prediction history","predictions"],["Inspection history","inspections"] ] as const)
        .map(([title,key])=><Records key={key} title={title} rows={data[key] as Row[]}/>)}
    </>}
  </section>;
}
