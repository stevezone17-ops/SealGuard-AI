"use client";
import {useEffect,useState} from "react";
import {useApplicationRequest} from "../lib/application-client";
import {WorkspaceOverview} from "./workspace-overview";
import {WorkspaceRecords,type Row} from "./workspace-records";
import {AssetDetail} from "./asset-detail";
import {FleetView} from "./fleet-view";
import {IntelligenceWorkspace} from "./intelligence-workspace";
import {WorkOrderManager} from "./work-order-manager";
export function WorkspaceModule({workspace,module,role}:{workspace:string;module:string;role:string}){
  const api=useApplicationRequest();
  const [revision,setRevision]=useState(0);
  const [assets,setAssets]=useState<Row[]>([]);
  const [selected,setSelected]=useState("");
  const path="workspaces/"+workspace;
  const history=module==="telemetry"||module==="twin";
  useEffect(()=>{let active=true;if(history)void api(path+"/assets").then(result=>{if(active)setAssets(result.assets as Row[]);}).catch(()=>{if(active)setAssets([]);});
    return()=>{active=false;};},[path,history,api]);
  const tabs:Record<string,number>={assets:0,alerts:1,maintenance:2,predictions:3,inspections:4,jobs:5,reports:5};
  if(module==="intelligence")return <IntelligenceWorkspace key={workspace} workspace={workspace} role={role}/>;
  if(module==="overview")return <WorkspaceOverview path={path} api={api} revision={revision}/>;
  if(module==="assets")return <FleetView workspace={workspace} role={role}/>;
  if(module==="maintenance")return <WorkOrderManager workspace={workspace} role={role}/>;
  if(history)return <><p>Choose an asset to inspect its stored histories. The selector shows the first bounded asset page.</p>
    <label>History asset<select value={selected} onChange={e=>setSelected(e.target.value)}><option value="">Choose asset</option>{assets.map(row=><option key={String(row.id)} value={String(row.id)}>{String(row.name)}</option>)}</select></label>
    {selected&&<AssetDetail key={selected} workspace={workspace} asset={selected} role={role}/>}</>;
  return <WorkspaceRecords key={module} path={path} role={role} api={api} moduleTab={tabs[module]} onChanged={()=>setRevision(value=>value+1)}/>;
}
