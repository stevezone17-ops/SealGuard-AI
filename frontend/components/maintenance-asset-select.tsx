"use client";
import {useEffect,useId,useState} from "react";
import type {Api,Row} from "./workspace-records";

export function MaintenanceAssetSelect({path,api}:{path:string;api:Api}){
  const hint=useId();
  const [query,setQuery]=useState(""),[page,setPage]=useState(1),[value,setValue]=useState("");
  const [result,setResult]=useState<{key:string;assets:Row[];total:number;error?:boolean}>();
  const key=`${path}/fleet?page_size=20&page=${page}&q=${encodeURIComponent(query)}`;
  const current=result?.key===key?result:undefined;
  useEffect(()=>{
    let active=true;
    void api(key).then(data=>{if(active)setResult({key,assets:data.assets as Row[],total:Number(data.total)});})
      .catch(()=>{if(active)setResult({key,assets:[],total:0,error:true});});
    return()=>{active=false;};
  },[api,key]);
  return <>
    <label>Find maintenance asset<input type="search" maxLength={128} value={query} onChange={event=>{setQuery(event.target.value);setPage(1);setValue("");}}/></label>
    <label>Maintenance asset<select name="asset_id" required value={current?value:""} aria-describedby={hint}
      onChange={event=>setValue(event.target.value)}>
      <option value="">Choose an asset</option>
      {current?.assets.map(asset=><option key={String(asset.id)} value={String(asset.id)}>{String(asset.name)} · {String(asset.external_id)}</option>)}
    </select></label>
    <p id={hint} role={current?.error?"alert":"status"}>{!current?"Loading workspace assets…":current.error?"Assets could not be loaded. Check your workspace access and reload before creating a work order.":current.total===0?"No matching assets in this workspace. Change the search or create an asset first.":`${current.total} matching assets. Page ${page} of ${Math.ceil(current.total/20)}. Choose an asset by name and code; selection is required.`}</p>
    <div className="iot-actions">
      <button type="button" disabled={!current||page===1} onClick={()=>{setPage(page-1);setValue("");}}>Previous asset choices</button>
      <button type="button" disabled={!current||page*20>=current.total} onClick={()=>{setPage(page+1);setValue("");}}>Next asset choices</button>
    </div>
  </>;
}
