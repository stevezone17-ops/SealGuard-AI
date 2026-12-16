"use client";
import {workspaceError} from "../lib/workspace-error";

import {useCallback,useEffect,useState,type FormEvent} from "react";
import {useRouter} from "next/navigation";
import {WorkspaceRecords,type Row} from "./workspace-records";
import {WorkspaceOverview} from "./workspace-overview";
import Link from "next/link";
import {workspaceModules} from "../lib/workspace-routes";

type Workspace = {id:string;name:string;role:string};

async function request(path:string, method="GET", body?:Row):Promise<Row> {
  const response = await fetch("/api/application/"+path,{
    method,headers:body?{"Content-Type":"application/json"}:{},
    body:body?JSON.stringify(body):undefined,cache:"no-store",
  });
  if (response.status===401) throw Error("Session ended", {cause:401});
  if (!response.ok) throw Error(workspaceError(response.status));
  return response.json();
}

export function WorkspaceConsole({email}: {email:string}) {
  const router = useRouter();
  const [workspaces,setWorkspaces] = useState<Workspace[]>([]);
  const [id,setId] = useState("");
  const [message,setMessage] = useState("");
  const [revision,setRevision] = useState(0);
  const workspace = workspaces.find(row=>row.id===id);

  const api = useCallback(async (path:string, method="GET", body?:Row) => {
    try { return await request(path,method,body); }
    catch (error) {
      if (error instanceof Error && error.cause===401) router.replace("/account/login");
      throw error;
    }
  }, [router]);

  const refresh = useCallback(async () => {
    const data = await api("workspaces");
    const items = data.workspaces as Workspace[];
    setWorkspaces(items);
    setId(current=>current || items[0]?.id || "");
  }, [api]);
  useEffect(()=>{
    let active = true;
    api("workspaces").then(data => {
      if (!active) return;
      const items = data.workspaces as Workspace[];
      setWorkspaces(items);
      setId(items[0]?.id || "");
    }).catch(()=>{ if (active) setMessage("Workspaces could not be loaded."); });
    return () => { active = false; };
  },[api]);

  async function submit(event:FormEvent<HTMLFormElement>, path:string, method:string) {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      await api(path,method,Object.fromEntries(new FormData(form)));
      if (path.endsWith("/change-password")) {
        router.replace("/account/login"); return;
      }
      await refresh();
      form.reset();
      setMessage("Saved.");
    } catch { setMessage("The change could not be saved."); }
  }

  async function logout() {
    try { await api("auth/logout","POST"); router.replace("/account/login"); router.refresh(); }
    catch { setMessage("Sign-out could not be completed."); }
  }
  return <>
    <header className="dashboard-header"><h1>Workspace operations</h1><p>{email}</p></header>
    <section className="panel iot-pane">
      <div className="iot-actions"><button type="button" onClick={()=>void logout()}>Sign out</button></div>
      <label>Workspace<select value={id} onChange={e=>setId(e.target.value)}>
        <option value="">Choose a workspace</option>
        {workspaces.map(row=><option value={row.id} key={row.id}>{row.name}</option>)}
      </select></label>
      <form className="account-fields" onSubmit={e=>void submit(e,"workspaces","POST")}>
        {workspaces.length===0&&<div><h2>Set up your first workspace</h2><p>Create a workspace to organize your assets, maintenance records and engineering history. You can add assets after creating it.</p></div>}
      <label>New workspace name<input name="name" maxLength={128} required/></label>
        <button>Create workspace</button>
      </form>
      {workspace?.role==="owner" && <form className="account-fields"
        onSubmit={e=>void submit(e,"workspaces/"+id,"PATCH")}>
        <label>Workspace name<input name="name" defaultValue={workspace.name} maxLength={128} required/></label>
        <button>Rename workspace</button>
      </form>}
      <details><summary>Profile settings</summary>
        <form className="account-fields" onSubmit={e=>void submit(e,"auth/me","PATCH")}>
          <label>Display name<input name="display_name" maxLength={100} required/></label><button>Save profile</button>
        </form>
        <form className="account-fields" onSubmit={e=>void submit(e,"auth/change-password","POST")}>
          <label>Current password<input type="password" name="current_password" autoComplete="current-password" minLength={12} required/></label>
          <label>New password<input type="password" name="new_password" autoComplete="new-password" minLength={12} required/></label>
          <button>Change password</button>
        </form>
      </details>
      <p role="status">{message}</p>
    </section>
    {workspace && <div key={id}><nav aria-label="Selected workspace modules" className="iot-actions">
      {Object.entries(workspaceModules).map(([key,label])=><Link key={key} href={`/dashboard/workspaces/${id}/${key}`}>{label}</Link>)}
      </nav><WorkspaceOverview path={"workspaces/"+id} api={api} revision={revision}/>
      <WorkspaceRecords path={"workspaces/"+id} role={workspace.role} api={api}
        onChanged={()=>setRevision(value=>value+1)}/></div>}
  </>;
}
