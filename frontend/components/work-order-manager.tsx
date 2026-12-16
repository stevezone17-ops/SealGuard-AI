"use client";
import {useEffect,useRef,useState,type FormEvent} from "react";
import {useApplicationRequest} from "../lib/application-client";
import {DataTable,EmptyState} from "./industrial-ui";
import type {Row} from "./workspace-records";

function localDate(value:unknown){
  if(!value)return "";
  const date=new Date(String(value));
  const pad=(part:number)=>String(part).padStart(2,"0");
  return `${date.getFullYear()}-${pad(date.getMonth()+1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}
export function WorkOrderManager({workspace,role}:{workspace:string;role:string}){
  const api=useApplicationRequest();
  const path="workspaces/"+workspace;
  const [orders,setOrders]=useState<Row[]>([]),[members,setMembers]=useState<Row[]>([]),[assets,setAssets]=useState<Row[]>([]);
  const [actor,setActor]=useState("");
  const [revision,setRevision]=useState(0),[assetQuery,setAssetQuery]=useState("");
  const [selected,setSelected]=useState<Row>();
  const [events,setEvents]=useState<Row[]>([]);
  const [message,setMessage]=useState("");
  const [busy,setBusy]=useState(false);
  const eventGeneration=useRef(0);
  const heading=useRef<HTMLHeadingElement>(null);
  const formRef=useRef<HTMLFormElement>(null);
  const focusForm=()=>requestAnimationFrame(()=>formRef.current?.querySelector<HTMLElement>("input:not([disabled]),select:not([disabled]),textarea:not([disabled])")?.focus());
  const configure=["owner","admin","engineer"].includes(role);
  const terminal=selected&&["closed","canceled"].includes(String(selected.status));
  const canEdit=configure||(role==="operator"&&selected?.assignee_id===actor);
  useEffect(()=>{let active=true;void Promise.all([api(path+"/work-orders"),api(path+"/maintenance-members"),api("auth/me")]).then(([records,eligible,me])=>{
    if(active){setOrders(records.orders as Row[]);setMembers(eligible.members as Row[]);setActor(String(me.id));}
  }).catch(()=>{if(active)setMessage("Maintenance records unavailable.");});return()=>{active=false;};},[path,api,revision]);
  useEffect(()=>{let active=true;void api(path+"/fleet?q="+encodeURIComponent(assetQuery)).then(result=>{if(active)setAssets(result.assets as Row[]);})
    .catch(()=>{if(active)setMessage("Asset lookup unavailable.");});return()=>{active=false;};},[path,api,assetQuery]);
  async function activity(id:string){const ticket=++eventGeneration.current;setEvents([]);
    try{const result=await api(path+"/work-orders/"+id+"/activity");if(ticket===eventGeneration.current)setEvents(result.events as Row[]);}
    catch{if(ticket===eventGeneration.current)setMessage("Activity history unavailable.");}}
  async function save(event:FormEvent<HTMLFormElement>){
    event.preventDefault();const form=event.currentTarget;
    const values:Row=Object.fromEntries(new FormData(form));
    if(!values.status)delete values.status;
    if(values.status==="closed"&&!String(values.completion_information??"").trim()){setMessage("Enter completion information before closing.");return;}
    for(const field of ["scheduled_at","due_at"])if(field in values)values[field]=values[field]?new Date(String(values[field])).toISOString():null;
    if("assignee_id" in values)values.assignee_id=values.assignee_id||null;
    if(selected&&values.assignee_id===selected.assignee_id)delete values.assignee_id;
    setBusy(true);
    try{const result=await api(path+"/work-orders"+(selected?"/"+selected.id:""),selected?"PATCH":"POST",values);
      setRevision(value=>value+1);setMessage("Work order saved.");setSelected(undefined);form.reset();
      requestAnimationFrame(()=>heading.current?.focus());
      await activity(String(result.id));
    }catch(error){setMessage(error instanceof Error?error.message:"Work order rejected.");}
    finally{setBusy(false);}
  }
  return <section className="panel iot-pane"><h2 ref={heading} tabIndex={-1}>Operational work orders</h2><p role="status">{message}</p>
    <p>Records describe authorized maintenance administration. Synthetic alerts do not establish physical maintenance instructions.</p>
    {configure&&<button type="button" onClick={()=>{setSelected(undefined);setEvents([]);focusForm();}}>New work order</button>}
    {(configure||selected&&canEdit)&&<form ref={formRef} key={String(selected?.id??"create")} className="account-fields" onSubmit={e=>void save(e)}>
      <h3>{selected?"Edit work order":"Create work order"}</h3>
      {!selected&&<><label>Find maintenance asset<input type="search" value={assetQuery} onChange={e=>setAssetQuery(e.target.value)}/></label>
        <label>Maintenance asset<select name="asset_id" required><option value="">Choose matching asset</option>{assets.map(asset=><option key={String(asset.id)} value={String(asset.id)}>{String(asset.name)} · {String(asset.external_id)}</option>)}</select></label>
        <p>Search returns a bounded server page; narrow the query to locate an asset.</p></>}
      <label>Work order title<input name="title" defaultValue={String(selected?.title??"")} maxLength={240} required disabled={!configure||!!terminal}/></label>
      <label>Assignee<select name="assignee_id" defaultValue={String(selected?.assignee_id??"")} disabled={!configure||!!terminal}>
        <option value="">Unassigned</option>{members.map(member=><option key={String(member.user_id)} value={String(member.user_id)}>{String(member.display_name||member.user_id)} · {String(member.role)}</option>)}</select></label>
      <label>Priority<select name="priority" defaultValue={String(selected?.priority??"normal")} disabled={!configure||!!terminal}>{["low","normal","high","urgent"].map(value=><option key={value}>{value}</option>)}</select></label>
      <label>Scheduled date<input type="datetime-local" name="scheduled_at" defaultValue={localDate(selected?.scheduled_at)} disabled={!configure||!!terminal}/></label>
      <label>Due date<input type="datetime-local" name="due_at" defaultValue={localDate(selected?.due_at)} disabled={!configure||!!terminal}/></label>
      <p>Scheduling uses this browser’s local timezone and is stored as UTC.</p>
      <label>Maintenance notes<textarea name="notes" maxLength={4000} defaultValue={String(selected?.notes??"")}/></label>
      {selected&&!terminal&&<><label>Requested status<select name="status"><option value="">Keep {String(selected.status)}</option>
        {selected.status==="open"?<option value="in_progress">Start</option>:<option value="closed">Complete</option>}<option value="canceled">Cancel</option></select></label>
        <label>Completion information<textarea name="completion_information" maxLength={4000} defaultValue={String(selected.completion_information??"")}/></label></>}
      <button disabled={busy}>{busy?"Saving…":"Save work order"}</button>
    </form>}
    {orders.length?<DataTable caption="Operational maintenance records" headers={["Title","State","Priority","Assignee","Schedule / due","Completion","Actions"]}>
      {orders.map(order=><tr key={String(order.id)}><th scope="row">{String(order.title)}</th><td>{String(order.status)}</td><td>{String(order.priority)}</td>
        <td>{String(order.assignee_id??"Unassigned")}</td><td>{String(order.scheduled_at??"Unscheduled")} / {String(order.due_at??"No due date")}</td>
        <td>{String(order.completed_at??"Completion timestamp not recorded")}<p>{String(order.completion_information??"")}</p></td><td>
          {(configure||role==="operator"&&order.assignee_id===actor)&&<button type="button" onClick={()=>{setSelected(order);void activity(String(order.id));focusForm();}}>Edit {String(order.title)}</button>}
          <button type="button" onClick={()=>void activity(String(order.id))}>Activity: {String(order.title)}</button></td></tr>)}
    </DataTable>:<EmptyState title="No maintenance records returned"/>}
    <section aria-label="Work order activity"><h3>Activity history</h3><p>Up to 200 recorded actions. Activity before this schema upgrade is unavailable.</p>
      <ol>{events.map(event=><li key={String(event.id)}><time>{String(event.created_at)}</time> · {String(event.action)} · actor {String(event.actor_id)}<details><summary>Recorded changes</summary><pre>{JSON.stringify(event.details,null,2)}</pre></details></li>)}</ol></section>
  </section>;
}
