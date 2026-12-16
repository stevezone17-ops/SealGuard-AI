"use client";
import {useEffect,useState,type FormEvent} from "react";
import {useApplicationRequest} from "../lib/application-client";
import type {ThresholdVersion} from "./sensor-chart";
export function ThresholdEditor({workspace,asset,sensor,unit,configure,onChange}:{workspace:string;asset:string;sensor:string;unit:string;configure:boolean;onChange:(rows:ThresholdVersion[])=>void}){
  const api=useApplicationRequest();
  const [revision,setRevision]=useState(0);
  const [message,setMessage]=useState("");
  const [versions,setVersions]=useState<ThresholdVersion[]>([]);
  const path=`workspaces/${workspace}/assets/${asset}/sensors/${sensor}/thresholds`;
  useEffect(()=>{let active=true;void api(path).then(result=>{if(active){onChange(result.thresholds as ThresholdVersion[]);setVersions(result.thresholds as ThresholdVersion[]);}})
    .catch(()=>{if(active)setMessage("Recorded thresholds unavailable.");});return()=>{active=false;};},[api,path,revision,onChange]);
  async function save(event:FormEvent<HTMLFormElement>){event.preventDefault();
    const form=event.currentTarget;const fields=new FormData(form);
    try{await api(path,"POST",{lower_bound:fields.get("lower_bound")?Number(fields.get("lower_bound")):null,
      upper_bound:fields.get("upper_bound")?Number(fields.get("upper_bound")):null,source_note:String(fields.get("source_note"))});
      setRevision(value=>value+1);setMessage("Reference thresholds recorded.");}
    catch{setMessage("Threshold change rejected. Check bounds and authorization.");}}
  return <section><h3>Recorded reference thresholds</h3>
    <p>Versioned chart references in {unit}; applies from recording time. Blank bounds clear the reference. Research alert rules and frozen model thresholds remain separate. At most 100 versions are shown.</p>
    <p role="status">{message}</p>{configure&&<form className="account-fields" onSubmit={e=>void save(e)}>
      <label>Lower reference bound ({unit})<input type="number" step="any" name="lower_bound"/></label>
      <label>Upper reference bound ({unit})<input type="number" step="any" name="upper_bound"/></label>
      <label>Threshold source or rationale<input name="source_note" minLength={1} maxLength={240} required/></label>
      <button>Record reference thresholds</button></form>}
    <ul>{versions.slice(0,10).map((version,index)=><li key={index}><time>{version.created_at}</time> · {version.lower_bound??"No lower bound"} to {version.upper_bound??"No upper bound"} {version.unit} · {version.source_note}</li>)}</ul>
    {!versions.length&&<p>No reference thresholds recorded.</p>}</section>;
}
