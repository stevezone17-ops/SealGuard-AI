"use client";

import Link from "next/link";
import {useState} from "react";

export function ApplicationToolbar({mode}:{mode:"research"|"database"}) {
  const [search,setSearch] = useState("");
  const destinations = mode==="research" ? [
    ["Live monitoring","/dashboard/digital-twin"],["Visual inspection","/dashboard/visual-inspection"],
    ["Predictive maintenance","/dashboard/predictive-maintenance"],["Model performance","/dashboard/model-performance"],
  ] : [["Workspace operations","/dashboard"]];
  return <div className="application-toolbar">
    <p>{mode==="research" ? "RESEARCH SIMULATION MODE" : "AUTHENTICATED DATABASE MODE"}</p>
    <details><summary>Navigate</summary>
      <label>Find a module<input type="search" value={search} onChange={e=>setSearch(e.target.value)}/></label>
      <ul>{destinations.filter(([label])=>label.toLowerCase().includes(search.toLowerCase()))
        .map(([label,url])=><li key={url}><Link href={url}>{label}</Link></li>)}</ul>
    </details>
    {mode==="research" && <Link href="/account/login">Sign in</Link>}
  </div>;
}
