"use client";
import {useState} from "react";
import {DataTable,EmptyState} from "./industrial-ui";
import type {Row} from "./workspace-records";

export function MaintenanceRecords({rows,kind,operate,configure,onAction,onEvents}:{rows:Row[];kind:"alerts"|"orders";operate:boolean;configure:boolean;onAction:(id:string,status?:string)=>void;onEvents:(id:string)=>Promise<Row[]>}){
  const [search,setSearch]=useState("");
  const [state,setState]=useState("");
  const [events,setEvents]=useState<Row[]>([]);
  const [eventMessage,setEventMessage]=useState("");
  const filtered=rows.filter(row=>(!state||String(row.state??row.status)===state)&&JSON.stringify(row).toLowerCase().includes(search.toLowerCase()));
  async function details(id:string){setEvents([]);setEventMessage("Loading event history…");try{const result=await onEvents(id);setEvents(result);setEventMessage(result.length?"Recorded alert events":"No recorded alert events.");}catch{setEventMessage("Alert history unavailable.");}}
  return <>
    <div className="fleet-controls"><label>Search {kind}<input type="search" value={search} onChange={e=>setSearch(e.target.value)}/></label>
      <label>Record state<select value={state} onChange={e=>setState(e.target.value)}><option value="">All</option>
        {[...new Set(rows.map(row=>String(row.state??row.status)))].map(value=><option key={value}>{value}</option>)}</select></label></div>
    <p>Showing {filtered.length} of {rows.length} returned records. Filters apply to this bounded page.</p>
    {filtered.length?<DataTable caption={kind==="alerts"?"Workspace alert center":"Maintenance work orders"} headers={["Record","Asset","State","Recorded at","Actions"]}>
      {filtered.map(row=><tr key={String(row.id)}><th scope="row"><details><summary>{String(row.rule??row.title??row.id)}</summary>
        <pre>{JSON.stringify(row,null,2)}</pre></details></th><td className="technical">{String(row.asset_id??"Unavailable")}</td>
        <td>{String(row.state??row.status)}</td><td><time>{String(row.created_at??"Unavailable")}</time></td><td>
          {kind==="alerts"?<><button type="button" onClick={()=>void details(String(row.id))}>Event history</button>
            {operate&&row.state==="open"&&<button type="button" onClick={()=>onAction(String(row.id))}>Acknowledge</button>}</>:
            configure&&["open","in_progress"].includes(String(row.status))&&<>
              <button type="button" onClick={()=>onAction(String(row.id),row.status==="open"?"in_progress":"closed")}>{row.status==="open"?"Start":"Close"}</button>
              <button type="button" onClick={()=>onAction(String(row.id),"canceled")}>Cancel work order</button></>}
        </td></tr>)}
    </DataTable>:<EmptyState title="No matching records"/>}
    {kind==="alerts"&&<section aria-label="Selected alert event history"><p role="status">{eventMessage}</p>
      <ol>{events.map((event,index)=><li key={index}><time>{String(event.created_at)}</time> · {String(event.action)}<pre>{JSON.stringify(event.details,null,2)}</pre></li>)}</ol></section>}
  </>;
}
