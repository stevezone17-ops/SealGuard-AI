"use client";

import { useEffect,useRef,useState, type FormEvent } from "react";
import {MaintenanceAssetSelect} from "./maintenance-asset-select";
import {AssetFleet} from "./asset-fleet";
import {SensorChart} from "./sensor-chart";
import {MaintenanceRecords} from "./maintenance-records";
import {HistoryRecords} from "./history-records";

export type Row = Record<string, unknown>;
export type Api = (path:string, method?:string, body?:Row) => Promise<Row>;

const fixed = ["Assets","Alerts","Work orders","Predictions","Inspections","Jobs"] as const;
const paths = ["assets","alerts","work-orders","history/predictions","history/inspections","jobs"];
const keys = ["assets","alerts","orders","items","items","jobs"];
const sensorCodes = ["pressure","flow","fluid_temperature","vibration","ambient_temperature",
  "speed","current","power","leakage_proxy"];

export function WorkspaceRecords({path,role,api,onChanged,moduleTab}: {path:string;role:string;api:Api;onChanged:()=>void;moduleTab?:number}) {
  const [tab,setTab] = useState(moduleTab??0);
  const [rows,setRows] = useState<Row[]>([]);
  const [asset,setAsset] = useState("");
  const [sensor,setSensor] = useState("");
  const [extra,setExtra] = useState<Row[]>([]);
  const [sensorRows,setSensorRows] = useState<Row[]>([]);
  const [message,setMessage] = useState("");
  const configure = ["owner","admin","engineer"].includes(role);
  const generation=useRef(0);
  useEffect(()=>{
    let active=true;
    const ticket=++generation.current;
    const index=moduleTab??0;
    api(path+"/"+paths[index]).then(result=>{
      if(active&&ticket===generation.current)setRows(result[keys[index]] as Row[]);
    }).catch(()=>{if(active&&ticket===generation.current)setMessage("Records could not be loaded.");});
    return()=>{active=false;};
  },[path,api,moduleTab]);

  async function load(index:number) {
    const ticket=++generation.current;
    setTab(index); setRows([]); setExtra([]); setMessage("Loading…");
    try {
      const result = await api(path + "/" + paths[index]);
      if(ticket!==generation.current)return;
      const items = result[keys[index]] as Row[];
      setRows(items);
      setMessage(items.length ? "" : "No records yet.");
    } catch { if(ticket===generation.current)setMessage("Records could not be loaded."); }
  }

  async function mutate(event:FormEvent<HTMLFormElement>, suffix:string, method="POST") {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await api(path+suffix,method,data);
      onChanged();
      await load(tab);
    } catch (error) { setMessage(error instanceof Error?error.message:"The change could not be saved. Check the selected asset and required fields."); }
  }

  async function readAsset(kind:"sensors"|"telemetry"|"snapshots", selected=asset) {
    const ticket=++generation.current;
    try {
      const query = kind === "telemetry" ? "?sensor_id="+encodeURIComponent(sensor) : "";
      const data = await api(path+"/assets/"+selected+"/"+kind+query);
      if(ticket!==generation.current)return;
      const items = data[kind === "telemetry" ? "events" : kind] as Row[];
      if (kind === "sensors") setSensorRows(items);
      setExtra(items);
      setMessage(items.length ? "" : "No records yet.");
    } catch { if(ticket===generation.current)setMessage("Asset history could not be loaded."); }
  }

  async function action(suffix:string, method="POST", payload?:Row) {
    try { await api(path+suffix,method,payload); onChanged(); await load(tab); }
    catch { await load(tab); setMessage("The requested action could not be completed. Records refreshed; its state may have changed."); }
  }
  return <section className="panel iot-pane">
    <h2>{moduleTab===undefined?"Workspace records":fixed[tab]}</h2>
    {moduleTab===undefined&&<div className="iot-actions">{fixed.map((label,index) => <button key={label} type="button"
      aria-pressed={tab===index} onClick={()=>void load(index)}>{label}</button>)}</div>}
    <p role="status">{message}</p>
    {tab===0 && configure && <form className="account-fields" onSubmit={e=>void mutate(e,"/assets")}>
      <label>Asset name<input name="name" required maxLength={128}/></label>
      <label>Asset code<input name="external_id" pattern="hydraulic-[0-9]{3}" placeholder="hydraulic-001" required/></label>
      <button>Create asset</button>
    </form>}
    {tab===0 && asset && <>
      <h3>Selected asset</h3>
      {configure && <form className="account-fields" onSubmit={e=>void mutate(e,"/assets/"+asset+"/sensors")}>
        <label>Sensor code<select name="code">{sensorCodes.map(code=><option key={code}>{code}</option>)}</select></label>
        <button>Configure sensor</button>
      </form>}
      <div className="iot-actions">
        <button type="button" onClick={()=>void readAsset("sensors")}>Sensors</button>
        <button type="button" onClick={()=>void readAsset("snapshots")}>Twin snapshots</button>
        <label>History sensor<select value={sensor} onChange={e=>setSensor(e.target.value)}>
          <option value="">Choose sensor</option>
          {sensorRows.map(row=><option key={String(row.id)} value={String(row.id)}>{String(row.code)}</option>)}
        </select></label>
        <button type="button" disabled={!sensor} onClick={()=>void readAsset("telemetry")}>Telemetry</button>
      </div>
      {extra.length>0 && typeof extra[0].event_time==="string" ?
        <SensorChart key={asset+sensor} label="Historical telemetry" unit={String(extra[0].unit??"")}
          points={extra.map(row=>({time:String(row.event_time),value:typeof row.value==="number"?row.value:null}))}/>:
        extra.length>0 && <pre>{JSON.stringify(extra,null,2)}</pre>}
    </>}
    {tab===2 && configure && <form className="account-fields" onSubmit={e=>void mutate(e,"/work-orders")}>
      <MaintenanceAssetSelect key={path} path={path} api={api}/>
      <label>Work order title<input name="title" required maxLength={240}/></label>
      <button>Create work order</button>
    </form>}
    {tab===5 && configure && <button type="button"
      onClick={()=>void action("/jobs","POST",{kind:"report",idempotency_key:crypto.randomUUID()})}>Queue workspace report</button>}
    {tab===5&&<button type="button" onClick={()=>void load(5)}>Refresh job status</button>}
    {tab===0 && <AssetFleet rows={rows} detailRoot={"/dashboard/"+path+"/assets"} onExplore={id=>{
      setAsset(id);setSensor("");setSensorRows([]);void readAsset("sensors",id);
    }}/>}
    {(tab===1||tab===2)&&<MaintenanceRecords key={tab} rows={rows} kind={tab===1?"alerts":"orders"}
      operate={role!=="viewer"} configure={configure}
      onAction={(id,status)=>void action(tab===1?"/alerts/"+id+"/acknowledge":"/work-orders/"+id,
        tab===1?"POST":"PATCH",status?{status}:undefined)}
      onEvents={async id=>{const result=await api(path+"/alerts/"+id+"/events");return result.events as Row[];}}/>}
    {tab>=3&&<HistoryRecords key={tab} rows={rows} kind={fixed[tab]}
      onCancel={tab===5&&configure?id=>void action("/jobs/"+id+"/cancel"):undefined}/>}
  </section>;
}
