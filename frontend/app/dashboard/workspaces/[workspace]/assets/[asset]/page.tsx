import {workspaceIdentity} from "../../../../../../lib/application-server";
import {AssetDetail} from "../../../../../../components/asset-detail";
export default async function AssetPage({params}:{params:Promise<{workspace:string;asset:string}>}){
  const {workspace,asset}=await params;
  const identity=await workspaceIdentity(workspace);
  return <><h1>Asset details</h1><p>{identity.name}</p><AssetDetail key={workspace+asset} workspace={workspace} asset={asset} role={identity.role}/></>;
}
