import {notFound} from "next/navigation";
import {workspaceIdentity} from "../../../../../lib/application-server";
import {workspaceModules} from "../../../../../lib/workspace-routes";
import {WorkspaceModule} from "../../../../../components/workspace-module";
export default async function WorkspacePage({params}:{params:Promise<{workspace:string;module:string}>}){
  const {workspace,module}=await params;
  if(!workspaceModules[module])notFound();
  const identity=await workspaceIdentity(workspace);
  return <><h1>{workspaceModules[module]}</h1><p>{identity.name} · {identity.role}</p>
    <WorkspaceModule key={workspace+module} workspace={workspace} module={module} role={identity.role}/></>;
}
