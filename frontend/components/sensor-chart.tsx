"use client";

import {useState} from "react";
import {ChartFrame,EmptyState} from "./industrial-ui";

export type Point={time:string;value:number|null};

export function SensorChart({points,unit,label,threshold,events=[],maxGapMs}:{points:Point[];unit:string;label:string;threshold?:number;events?:{time:string;label:string}[];maxGapMs?:number}) {
  const [windowSize,setWindowSize] = useState(100);
  const [offset,setOffset] = useState(0);
  const [hover,setHover] = useState<number|null>(null);
  const end=Math.max(1,points.length-Math.min(offset,Math.max(0,points.length-1)));
  const shown=points.slice(Math.max(0,end-windowSize),end);
  const values=shown.flatMap(point=>point.value===null?[]:[point.value]);
  if(!values.length)return <EmptyState title="No observed sensor measurements"/>;
  const min=Math.min(...values,threshold??Infinity);
  const max=Math.max(...values,threshold??-Infinity);
  const y=(value:number)=>140-(value-min)/(max-min||1)*120;
  const startTime=Date.parse(shown[0].time);
  const duration=Date.parse(shown.at(-1)!.time)-startTime;
  const timeX=(time:string)=>45+(Date.parse(time)-startTime)*530/(duration||1);
  const x=(index:number)=>duration>0?timeX(shown[index].time):45+index*530/Math.max(1,shown.length-1);
  const segments:string[]=[];
  let segment="";
  shown.forEach((point,index)=>{
    if(index>0&&maxGapMs!==undefined&&Date.parse(point.time)-Date.parse(shown[index-1].time)>maxGapMs){
      if(segment)segments.push(segment);segment="";
    }
    if(point.value===null){if(segment)segments.push(segment);segment="";}
    else segment+=(segment?" ":"")+x(index)+","+y(point.value);
  });
  if(segment)segments.push(segment);
  const average=values.reduce((sum,value)=>sum+value,0)/values.length;
  const rolling=shown.map((point,index)=>{
    const window=shown.slice(Math.max(0,index-4),index+1);
    return point.value===null||window.some((item,i)=>item.value===null||(i>0&&maxGapMs!==undefined&&Date.parse(item.time)-Date.parse(window[i-1].time)>maxGapMs))?null:
      window.reduce((sum,item)=>sum+item.value!,0)/window.length;
  });
  return <ChartFrame title={label} summary={`${values.length} observations · ${shown.length-values.length} missing · min ${Math.min(...values).toFixed(2)} · max ${Math.max(...values).toFixed(2)} ${unit}`}>
    <div className="iot-actions">
      <label>Visible samples<select value={windowSize} onChange={e=>setWindowSize(+e.target.value)}>
        {[25,50,100,200].map(size=><option key={size}>{size}</option>)}</select></label>
      <button type="button" className="ui-button" disabled={offset+windowSize>=points.length}
        onClick={()=>setOffset(offset+25)}>Earlier</button>
      <button type="button" className="ui-button" disabled={!offset} onClick={()=>setOffset(Math.max(0,offset-25))}>Later</button>
    </div>
    <svg viewBox="0 0 600 185" role="img" aria-label={`${label} in ${unit}`}
      onPointerMove={e=>{const r=e.currentTarget.getBoundingClientRect();
        const position=(e.clientX-r.left)/r.width*600;
        setHover(shown.reduce((nearest,_,index)=>Math.abs(x(index)-position)<Math.abs(x(nearest)-position)?index:nearest,0));}}
      onPointerLeave={()=>setHover(null)}>
      <line x1="45" y1="140" x2="575" y2="140" stroke="var(--line)"/>
      {segments.map((path,index)=><polyline key={index} points={path} fill="none" stroke="var(--chart-1)" strokeWidth="2"/>)}
      {shown.length===1&&shown[0].value!==null&&<circle cx={x(0)} cy={y(shown[0].value)} r="4" fill="var(--chart-1)"/>}
      {rolling.map((value,index)=>index>0&&value!==null&&rolling[index-1]!==null&&
        <line key={index} x1={x(index-1)} y1={y(rolling[index-1]!)} x2={x(index)} y2={y(value)} stroke="var(--chart-2)"/>)}
      <line x1="45" y1={y(average)} x2="575" y2={y(average)} stroke="var(--chart-2)" strokeDasharray="4 4"/>
      {threshold!==undefined&&<line x1="45" y1={y(threshold)} x2="575" y2={y(threshold)} stroke="var(--warning)" strokeDasharray="6 3"/>}
      {events.filter(event=>Date.parse(event.time)>=startTime&&Date.parse(event.time)<=startTime+duration).map((event,index)=>
        <line key={index} x1={timeX(event.time)} x2={timeX(event.time)} y1="20" y2="140" stroke="var(--warning)" strokeDasharray="2 3"><title>{event.label} · {event.time}</title></line>)}
      <text x="2" y="18" fill="var(--muted)" fontSize="11">{max.toFixed(1)}</text>
      <text x="2" y="144" fill="var(--muted)" fontSize="11">{min.toFixed(1)}</text>
      <text x="45" y="175" fill="var(--muted)" fontSize="11">{shown[0]?.time.slice(11,19)} UTC</text>
      <text x="485" y="175" fill="var(--muted)" fontSize="11">{shown.at(-1)?.time.slice(11,19)}</text>
      {hover!==null&&shown[hover]?.value!==null&&<circle cx={x(hover)} cy={y(shown[hover].value!)} r="4" fill="var(--chart-2)"/>}
    </svg>
    <p aria-live="polite">{hover!==null ? `${shown[hover]?.time} · ${shown[hover]?.value??"Missing"} ${unit}`:
      `Window mean ${average.toFixed(2)} ${unit}. Dashed blue: window mean. Solid blue: five-sample rolling mean. Amber vertical: recorded alert. Missing values break both traces.${maxGapMs?` Gaps above ${maxGapMs/1000}s also break traces.`:""}`}</p>
    <details><summary>Observed values</summary><div className="ui-table-scroll"><table>
      <thead><tr><th scope="col">UTC time</th><th scope="col">{unit}</th></tr></thead>
      <tbody>{shown.map((point,index)=><tr key={index}><td>{point.time}</td><td>{point.value??"Missing"}</td></tr>)}</tbody>
    </table></div></details>
  </ChartFrame>;
}
