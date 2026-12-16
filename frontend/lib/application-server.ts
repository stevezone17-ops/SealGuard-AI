import {cookies} from "next/headers";
import {notFound,redirect} from "next/navigation";
export async function workspaceIdentity(id:string){
  if(process.env.SEALGUARD_APPLICATION_MODE!=="postgresql")notFound();
  if(!/^[0-9a-f-]{36}$/.test(id))notFound();
  const session=(await cookies()).get("sealguard_session")?.value;
  if(!session)redirect("/account/login");
  const response=await fetch(new URL("/api/v1/workspaces/"+id,process.env.SEALGUARD_API_URL??"http://127.0.0.1:8000"),{
    headers:{Cookie:"sealguard_session="+session},cache:"no-store",signal:AbortSignal.timeout(10000)});
  if(response.status===401)redirect("/account/login");
  if(!response.ok)notFound();
  return response.json() as Promise<{name:string;role:string}>;
}
