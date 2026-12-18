"use client";
import {GlobalAttributionPlots} from "./global-attribution-plots";
import type {Row} from "./workspace-records";
export function ExplanationCharts({result,position}:{result:Row;position:number}){
 const records=result.records as Row[]|undefined;if(!records?.length)return null;
 const row=records[Math.min(position,records.length-1)],features=row.features as Row[];
 const segments=features.map((feature,index)=>{const start=Number(row.baseline)+features.slice(0,index).reduce((sum,item)=>sum+Number(item.contribution),0);return {feature,start,end:start+Number(feature.contribution)};});
 const values=[Number(row.baseline),...segments.map(s=>s.end)],minimum=Math.min(...values)-.5,maximum=Math.max(...values)+.5;
 const x=(value:number)=>220+(value-minimum)/(maximum-minimum)*440;
 const global=result.global as Record<string,number>;
 const largest=Math.max(...Object.values(global),.001);
 return <><figure><svg viewBox={`0 0 700 ${features.length*32+65}`} role="img" aria-label="Waterfall of signed feature contributions reconstructing the raw model margin" style={{width:"100%",height:"auto"}}>
 <text x="5" y="18" fill="currentColor">Baseline {Number(row.baseline).toFixed(4)} → margin {Number(row.explained_output).toFixed(4)}</text>
 {segments.map(({feature,start,end},index)=><g key={String(feature.feature)}><text x="5" y={index*32+45} fill="currentColor" fontSize="12">{String(feature.label)}</text><rect x={Math.min(x(start),x(end))} y={index*32+28} width={Math.max(1,Math.abs(x(end)-x(start)))} height="20" fill={end>=start?"#edb985":"#8cdbcc"}/><text x="665" y={index*32+43} fill="currentColor" fontSize="10">{Number(feature.contribution).toFixed(2)}</text></g>)}</svg><figcaption>Declared-output waterfall. Warm bars increase the output; teal bars decrease it. Exact values are in the contribution table.</figcaption></figure>
 <GlobalAttributionPlots result={result}/><details><summary>Global importance and contribution distributions ({records.length} development examples)</summary><div role="region" aria-label="Global feature importance" tabIndex={0} className="table-scroll"><table><caption>Mean absolute contribution in declared output units</caption><thead><tr><th scope="col">Feature</th><th scope="col">Mean absolute contribution</th></tr></thead><tbody>{Object.entries(global).sort((a,b)=>b[1]-a[1]).map(([name,value])=><tr key={name}><th scope="row">{name}</th><td>{value.toFixed(5)}<meter aria-label={name+" mean absolute contribution"} min={0} max={largest} value={value}/></td></tr>)}</tbody></table></div>
 <p>Reference: {String(result.reference??"Unavailable")}. Summaries use the displayed observations; provenance distinguishes validation subsets from submitted inputs. Correlated features share attribution; importance is not causation.</p>
 {features.map((feature,index)=>{const terms=records.map(record=>(record.features as Row[])[index]);return <details key={String(feature.feature)}><summary>{String(feature.label)}: contribution distribution and dependence values</summary><div role="region" aria-label={String(feature.label)+" dependence table"} tabIndex={0} className="table-scroll"><table><caption>Development feature values and signed contributions</caption><thead><tr><th scope="col">Example</th><th scope="col">Feature value</th><th scope="col">Contribution</th></tr></thead><tbody>{terms.map((term,i)=><tr key={i}><th scope="row">{i+1}</th><td>{String(term.value)}</td><td>{Number(term.contribution).toFixed(5)}</td></tr>)}</tbody></table></div></details>;})}</details></>;
}
