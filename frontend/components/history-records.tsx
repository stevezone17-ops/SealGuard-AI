"use client";
import {useState} from "react";
import {DataTable,EmptyState} from "./industrial-ui";
import type {Row} from "./workspace-records";

export function HistoryRecords({rows,kind,onCancel}:{rows:Row[];kind:string;onCancel?:(id:string)=>void}){
  const [search,setSearch]=useState("");
  const [model,setModel]=useState("");
  const [asset,setAsset]=useState("");
  const [from,setFrom]=useState("");
  const [to,setTo]=useState("");
  const modelOf=(row:Row)=>String(row.model_id??row.kind??"");
  const assetOf=(row:Row)=>String(row.asset_id??"");
  const filtered=rows.filter(row=>{
    const date=String(row.created_at??"").slice(0,10);
    return JSON.stringify(row).toLowerCase().includes(search.toLowerCase())&&(!model||modelOf(row)===model)&&
      (!asset||assetOf(row)===asset)&&(!from||date>=from)&&(!to||date<=to);
  });
  function download(){
    const safe=(value:unknown)=>{let text=typeof value==="object"?JSON.stringify(value):String(value??"");
      if(/^[=+@\-\t\r]/.test(text))text="'"+text;return '"'+text.replaceAll('"','""')+'"';};
    const fields=["id","asset_id","model_id","kind","state","created_at","result"];
    const csv=[fields.join(","),...filtered.map(row=>fields.map(field=>safe(row[field])).join(","))].join("\r\n");
    const url=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));
    const link=document.createElement("a");link.href=url;link.download="sealguard-"+kind+"-bounded-page.csv";link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  return <section className="report-workspace"><h3>{kind} history and report</h3>
    <p>Authorized returned records only. Filters and exports cover this bounded page. Results preserve source provenance; no missing values are estimated.</p>
    <div className="fleet-controls"><label>Search history<input type="search" value={search} onChange={e=>setSearch(e.target.value)}/></label>
      <label>Model or job kind<select value={model} onChange={e=>setModel(e.target.value)}><option value="">All</option>{[...new Set(rows.map(modelOf))].filter(Boolean).map(value=><option key={value}>{value}</option>)}</select></label>
      <label>History asset<select value={asset} onChange={e=>setAsset(e.target.value)}><option value="">All</option>{[...new Set(rows.map(assetOf))].filter(Boolean).map(value=><option key={value}>{value}</option>)}</select></label>
      <label>From date<input type="date" value={from} onChange={e=>setFrom(e.target.value)}/></label>
      <label>Through date<input type="date" value={to} min={from} onChange={e=>setTo(e.target.value)}/></label>
    </div><p>{filtered.length} of {rows.length} returned records</p>
    <div className="iot-actions"><button type="button" disabled={!filtered.length} onClick={download}>Export visible CSV</button>
      <button type="button" onClick={()=>window.print()}>Print current workspace</button></div>
    {filtered.length?<DataTable caption={`${kind} records`} headers={["Identifier","Model / kind","Recorded at","State / result","Actions"]}>
      {filtered.map(row=><tr key={String(row.id)}><th scope="row" className="technical">{String(row.id)}</th><td>{modelOf(row)||"Unavailable"}</td>
        <td><time>{String(row.created_at??"Unavailable")}</time></td><td>{String(row.state??"Recorded")}<details><summary>Record details</summary><pre>{JSON.stringify(row,null,2)}</pre></details></td>
        <td>{onCancel&&row.state==="queued"&&<button type="button" onClick={()=>onCancel(String(row.id))}>Cancel queued job</button>}</td></tr>)}
    </DataTable>:<EmptyState title="No matching history records"/>}
  </section>;
}
