"use client";

import {useEffect,useState} from "react";
import {Metric,EmptyState,DataTable} from "./industrial-ui";
import type {Api,Row} from "./workspace-records";

export function WorkspaceOverview({path,api,revision}:{path:string;api:Api;revision:number}) {
  const [data,setData] = useState<Row>();
  const [failed,setFailed] = useState(false);
  useEffect(()=>{
    let active=true;
    void api(path+"/fleet/summary").then(result=>{if(active){setData(result);setFailed(false);}})
      .catch(()=>{if(active){setData(undefined);setFailed(true);}});
    return()=>{active=false;};
  },[path,api,revision]);
  const sum=(value:unknown)=>Object.values((value??{}) as Record<string,number>).reduce((total,count)=>total+count,0);
  const metrics=data?{"Registered assets":Number(data.assets),"Recorded alerts":sum(data.alerts),"Work orders":sum(data.maintenance),
    "Predictions":Number(data.predictions),"Visual inspections":Number(data.inspections),"My jobs":Number(data.jobs)}:{};
  return <section className="panel iot-pane"><h2>Workspace overview</h2>
    <p className="ui-muted">Counts cover the complete authorized workspace in PostgreSQL. Jobs are scoped to the current user.</p>
    {data?<><dl className="overview-metrics">{Object.entries(metrics).map(([label,value])=>
      <Metric key={label} label={label} value={value} source="PostgreSQL aggregate · all workspace records"/>)}</dl>
      <p>Observed {String(data.observed_at)} · query {Number(data.query_ms).toFixed(1)} ms</p>
      <p>{String(data.freshness_definition)} Silence window: {String(data.silence_seconds)} seconds.</p>
      {([ ["Recorded asset conditions","conditions"],["Alert states","alerts"],["Maintenance states","maintenance"],["Sensor freshness","sensors"] ] as const).map(([title,key])=>
        <DataTable key={key} caption={title} headers={["Recorded category","Count"]}>{Object.entries(data[key] as Record<string,number>).map(([name,count])=>
          <tr key={name}><th scope="row">{name}</th><td>{count}</td></tr>)}</DataTable>)}
    </>:<EmptyState title={failed?"Workspace aggregates unavailable":"Loading workspace aggregates"}/>}
  </section>;
}
