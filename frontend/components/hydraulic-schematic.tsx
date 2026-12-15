"use client";

const names=["Reservoir","Motor","Pump","Valve","Actuator","Cooler","Accumulator","Seal"];
const positions=[[60,200],[60,70],[185,70],[310,70],[455,70],[455,200],[310,200],[550,70]];
export function HydraulicSchematic({selected,onSelect}:{selected:string;onSelect:(name:string)=>void}){
  return <>
    <div className="iot-actions">{names.map(name=><button type="button" key={name}
      aria-pressed={selected===name} onClick={()=>onSelect(name)}>{name}</button>)}</div>
    <svg viewBox="0 0 640 260" role="img" aria-label={`Conceptual hydraulic circuit. Selected component ${selected}`}>
      <defs><marker id="flow-direction" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6" fill="none" stroke="var(--chart-1)"/></marker></defs>
      <path d="M60 177V110H185V70H280 M340 70H425 M485 70H550V200H485 M425 200H60 M310 100V170"
        fill="none" stroke="var(--chart-1)" strokeWidth="2" markerEnd="url(#flow-direction)"/>
      <path d="M90 70H155" stroke="var(--muted)" strokeDasharray="5 3"/>
      {names.map((name,index)=>{const [x,y]=positions[index];return <g key={name}>
        <rect x={x-31} y={y-29} width="62" height="58" rx="4" fill={selected===name?"var(--accent-light)":"var(--surface)"}
          stroke={selected===name?"var(--accent)":"var(--line)"} strokeWidth={selected===name?3:1}/>
        {name==="Pump"?<><circle cx={x} cy={y} r="19" fill="none" stroke="var(--ink)"/><path d={`M${x-8} ${y-8}L${x+12} ${y}L${x-8} ${y+8}Z`} fill="var(--ink)"/></>:
        name==="Reservoir"?<path d={`M${x-20} ${y-15}V${y+14}H${x+20}V${y-15}`} fill="none" stroke="var(--ink)"/>:
        name==="Actuator"?<path d={`M${x-22} ${y-15}H${x+8}V${y+15}H${x-22}Z M${x} ${y-15}V${y+15} M${x} ${y}H${x+26}`} fill="none" stroke="var(--ink)"/>:
        name==="Valve"?<path d={`M${x-20} ${y-18}L${x+20} ${y+18} M${x-20} ${y+18}L${x+20} ${y-18}`} stroke="var(--ink)"/>:
        <text x={x} y={y+5} textAnchor="middle" fill="var(--ink)" fontSize="14">{name==="Motor"?"M":name==="Cooler"?"HX":name==="Accumulator"?"ACC":"S"}</text>}
        <text x={x} y={y+47} textAnchor="middle" fill="var(--ink)" fontSize="12">{name}</text>
      </g>;})}
    </svg>
    <p className="ui-muted">Conceptual research topology. Solid lines: hydraulic connections; dashed: motor coupling. Symbols are simplified. Flow direction is illustrative; no physical network solver or pressure relief model is available.</p>
  </>;
}
