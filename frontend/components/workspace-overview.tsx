"use client";

import {useEffect,useState} from "react";
import {Metric,EmptyState} from "./industrial-ui";
import type {Api,Row} from "./workspace-records";

export function WorkspaceOverview({path,api,revision}:{path:string;api:Api;revision:number}) {
  const [counts,setCounts] = useState<Record<string,number|null>>({});
  useEffect(()=>{
    let active=true;
    const sources = [["Registered assets","assets","assets"],["Recorded alerts","alerts","alerts"],
      ["Work orders","work-orders","orders"],["Predictions","history/predictions","items"],
      ["Visual inspections","history/inspections","items"],["My jobs","jobs","jobs"]];
    void Promise.all(sources.map(async([label,endpoint,key])=>{
      try {
        const result=await api(path+"/"+endpoint);
        return [label,(result[key] as Row[]).length] as const;
      } catch { return [label,null] as const; }
    })).then(entries=>{if(active)setCounts(Object.fromEntries(entries));});
    return()=>{active=false;};
  },[path,api,revision]);
  return <section className="panel iot-pane"><h2>Workspace overview</h2>
    <p className="ui-muted">Counts reflect the first bounded API page. Active monitoring and freshness require an asset history query.</p>
    {Object.keys(counts).length?<dl className="overview-metrics">{Object.entries(counts).map(([label,value])=>
      <Metric key={label} label={label} value={value??"Unavailable"} source="Current workspace · bounded records"/>)}</dl>:
      <EmptyState title="Loading workspace records"/>}
  </section>;
}
