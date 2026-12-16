"use client";
import type {ReactNode} from "react";
import Link from "next/link";
import {usePathname} from "next/navigation";
import {WorkspaceConsole} from "./workspace-console";
import {workspaceModules} from "../lib/workspace-routes";
export function DatabaseShell({email,children}:{email:string;children:ReactNode}){
  const path=usePathname();
  const workspace=path.match(/^\/dashboard\/workspaces\/([0-9a-f-]{36})\//)?.[1];
  return <><nav aria-label="Authenticated dashboard modules" className="iot-actions">
    <Link href="/dashboard">Workspaces and account</Link>
    {workspace&&Object.entries(workspaceModules).map(([key,label])=><Link key={key}
      href={`/dashboard/workspaces/${workspace}/${key}`} aria-current={path.endsWith("/"+key)?"page":undefined}>{label}</Link>)}
  </nav>{path==="/dashboard"?<WorkspaceConsole email={email}/>:children}</>;
}
