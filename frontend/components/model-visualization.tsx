import {DataTable,EmptyState} from "./industrial-ui";

export function FeatureImportance({values}:{values:Record<string,number>}){
  const entries=Object.entries(values).filter(([,value])=>Number.isFinite(value)).sort((a,b)=>b[1]-a[1]);
  const bound=Math.max(...entries.map(([,value])=>Math.abs(value)),0.001);
  return entries.length?<><p>Validation permutation importance: average precision decrease. Association does not establish causality. Negative values indicate improved validation score after permutation.</p>
    <DataTable caption="Observed global permutation importance" headers={["Feature","Importance","Relative magnitude"]}>
      {entries.map(([name,value])=><tr key={name}><th scope="row">{name}</th><td>{value.toFixed(4)}</td>
        <td><meter aria-label={`${name} absolute magnitude`} min="0" max={bound} value={Math.abs(value)}/></td></tr>)}
    </DataTable></>:<EmptyState title="Explanation values unavailable"/>;
}

export function ModelScores({f1,balanced}:{f1?:number;balanced?:number}){
  return <DataTable caption="Frozen classification metrics" headers={["Metric","Value","Scale 0–1"]}>
    {[["Macro F1",f1],["Balanced accuracy",balanced]].map(([name,value])=><tr key={String(name)}>
      <th scope="row">{name}</th><td>{typeof value==="number"?value.toFixed(3):"Unavailable"}</td>
      <td>{typeof value==="number"?<meter aria-label={String(name)} min="0" max="1" value={value}/>:"Unavailable"}</td></tr>)}
  </DataTable>;
}
