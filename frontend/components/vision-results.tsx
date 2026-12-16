import {DataTable,EmptyState} from "./industrial-ui";

type Evaluation={id:string;image_auroc?:number;image_ap?:number;f1?:number;pixel_auroc?:number;pixel_ap?:number;iou?:number;median_seconds?:number;license?:string};
export async function VisionResults(){
  let rows:Evaluation[]=[];
  try{
    const base=process.env.SEALGUARD_API_URL??"http://127.0.0.1:8000";
    const response=await fetch(new URL("/api/v1/vision/models",base),{cache:"no-store",signal:AbortSignal.timeout(2500),redirect:"error"});
    if(response.ok){
      const inventory=await response.json() as {models:string[]};
      rows=(await Promise.all(inventory.models.map(async id=>{
        const result=await fetch(new URL("/api/v1/vision/models/"+encodeURIComponent(id),base),{cache:"no-store",signal:AbortSignal.timeout(2500),redirect:"error"});
        return result.ok?await result.json() as Evaluation:null;
      }))).filter((row):row is Evaluation=>row!==null);
    }
  }catch{/* An unavailable report does not invalidate the upload workspace. */}
  const metric=(value:number|undefined)=>value===undefined?"Unavailable":value.toFixed(4);
  return <section className="panel iot-pane"><h2>Frozen metal_nut benchmark</h2>
    {rows.length?<DataTable caption="Official held-out visual evaluation" headers={["Model","Image AUROC","Image AP","Image F1","Pixel AUROC","Pixel AP","Mask IoU","Median scoring ms"]}>
      {rows.map(row=><tr key={row.id}><th scope="row">{row.id}</th><td>{metric(row.image_auroc)}</td><td>{metric(row.image_ap)}</td>
        <td>{metric(row.f1)}</td><td>{metric(row.pixel_auroc)}</td><td>{metric(row.pixel_ap)}</td><td>{metric(row.iou)}</td>
        <td>{row.median_seconds===undefined?"Unavailable":(row.median_seconds*1000).toFixed(1)}</td></tr>)}
    </DataTable>:<EmptyState title="Frozen evaluation reports unavailable"/>}
    <p>PatchCore-inspired reference: 24 of 93 anomalies missed. Mask IoU 0.0226 indicates weak localization despite image AUROC 0.9472. Scores support benchmark research, not rubber seal validation. Dataset license: CC BY-NC-SA 4.0.</p>
  </section>;
}
