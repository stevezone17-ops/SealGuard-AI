"use client";

import {useState} from "react";
import {DataTable,EmptyState} from "./industrial-ui";
import Link from "next/link";
import type {Row} from "./workspace-records";

export function AssetFleet({rows,onExplore,detailRoot}:{rows:Row[];onExplore:(id:string)=>void;detailRoot?:string}) {
  const [search,setSearch] = useState("");
  const [sort,setSort] = useState("name");
  const [page,setPage] = useState(0);
  const [showCode,setShowCode] = useState(true);
  const matches = rows.filter(row=>(String(row.name)+" "+String(row.external_id)).toLowerCase()
    .includes(search.toLowerCase())).sort((a,b)=>String(a[sort]).localeCompare(String(b[sort])));
  const pages = Math.max(1,Math.ceil(matches.length/10));
  const current = Math.min(page,pages-1);
  return <>
    <div className="fleet-controls">
      <label>Search assets<input type="search" value={search} onChange={e=>{setSearch(e.target.value);setPage(0);}}/></label>
      <label>Sort by<select value={sort} onChange={e=>setSort(e.target.value)}>
        <option value="name">Name</option><option value="external_id">Identifier</option></select></label>
      <label><input type="checkbox" checked={showCode} onChange={e=>setShowCode(e.target.checked)}/> Show asset code</label>
    </div>
    {matches.length ? <DataTable caption="Registered workspace assets" headers={showCode?
      ["Name","Asset code","Recorded state","Details"]:["Name","Recorded state","Details"]}>
      {matches.slice(current*10,current*10+10).map(row=><tr key={String(row.id)}>
        <th scope="row">{String(row.name)}</th>{showCode&&<td className="technical">{String(row.external_id)}</td>}
        <td>Snapshot required</td><td>{detailRoot&&<Link href={detailRoot+"/"+row.id}>Asset details: {String(row.name)}</Link>}<button type="button" className="ui-button"
          onClick={()=>onExplore(String(row.id))}>Explore {String(row.name)}</button></td>
      </tr>)}
    </DataTable>:<EmptyState title="No matching assets"/>}
    <div className="iot-actions">
      <button type="button" className="ui-button" disabled={!current} onClick={()=>setPage(current-1)}>Previous page</button>
      <span>Page {current+1} of {pages}</span>
      <button type="button" className="ui-button" disabled={current+1>=pages} onClick={()=>setPage(current+1)}>Next page</button>
    </div>
  </>;
}
