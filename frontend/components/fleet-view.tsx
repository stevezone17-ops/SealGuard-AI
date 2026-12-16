"use client";
import Link from "next/link";
import {useEffect,useState,type FormEvent} from "react";
import {useApplicationRequest} from "../lib/application-client";
import {DataTable,EmptyState} from "./industrial-ui";
import type {Row} from "./workspace-records";
export function FleetView({workspace,role}:{workspace:string;role:string}){
  const api=useApplicationRequest();
  const [page,setPage]=useState(1);
  const [q,setQuery]=useState("");
  const [sort,setSort]=useState("name");
  const [direction,setDirection]=useState("asc");
  const [condition,setCondition]=useState("");
  const [data,setData]=useState<Row>();
  const [revision,setRevision]=useState(0);
  const [message,setMessage]=useState("");
  const query=new URLSearchParams({page:String(page),page_size:"20",q,sort,direction,condition}).toString();
  useEffect(()=>{let active=true;void api(`workspaces/${workspace}/fleet?${query}`).then(result=>{
    if(active)setData(result);
  }).catch(()=>{if(active)setMessage("Fleet query unavailable.");});return()=>{active=false;};},[api,workspace,query,revision]);
  async function create(event:FormEvent<HTMLFormElement>){
    event.preventDefault();const form=event.currentTarget;
    try{await api(`workspaces/${workspace}/assets`,"POST",Object.fromEntries(new FormData(form)));
      form.reset();setPage(1);setQuery("");setCondition("");setRevision(value=>value+1);setMessage("Asset created.");}
    catch{setMessage("Asset creation rejected.");}
  }
  const rows=(data?.assets??[]) as Row[];
  const total=Number(data?.total??0);
  return <section className="panel iot-pane"><p role="status">{message}</p>
    {["owner","admin","engineer"].includes(role)&&<form className="account-fields" onSubmit={e=>void create(e)}>
      <label>Asset name<input name="name" required maxLength={128}/></label>
      <label>Asset code<input name="external_id" pattern="hydraulic-[0-9]{3}" required/></label><button>Create asset</button></form>}
    <div className="fleet-controls"><label>Server asset search<input type="search" value={q} onChange={e=>{setQuery(e.target.value);setPage(1);}}/></label>
      <label>Server sort<select value={sort} onChange={e=>{setSort(e.target.value);setPage(1);}}>{["name","external_id","created_at"].map(value=><option key={value}>{value}</option>)}</select></label>
      <label>Sort direction<select value={direction} onChange={e=>{setDirection(e.target.value);setPage(1);}}><option value="asc">Ascending</option><option value="desc">Descending</option></select></label>
      <label>Recorded condition<input value={condition} placeholder="All conditions" onChange={e=>{setCondition(e.target.value);setPage(1);}}/></label>
    </div>
    <p>{total} matching assets · page {page} of {Math.max(1,Math.ceil(total/20))} · server query {Number(data?.query_ms??0).toFixed(1)} ms</p>
    <p>Conditions come from the latest stored twin snapshot. Insufficient data does not imply normal operation.</p>
    {rows.length?<DataTable caption="Server-paginated asset fleet" headers={["Name","Code","Recorded condition","Details"]}>
      {rows.map(row=><tr key={String(row.id)}><th scope="row">{String(row.name)}</th><td>{String(row.external_id)}</td><td>{String(row.condition)}</td>
        <td><Link href={`/dashboard/workspaces/${workspace}/assets/${row.id}`}>Asset details: {String(row.name)}</Link></td></tr>)}
    </DataTable>:<EmptyState title={data?"No matching assets":"Loading fleet"}/>}
    <div className="iot-actions"><button type="button" disabled={page===1} onClick={()=>setPage(page-1)}>Previous fleet page</button>
      <button type="button" disabled={page*20>=total} onClick={()=>setPage(page+1)}>Next fleet page</button></div>
  </section>;
}
