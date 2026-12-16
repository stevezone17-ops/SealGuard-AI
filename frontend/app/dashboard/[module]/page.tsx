import { notFound,redirect } from "next/navigation";
import { Breadcrumbs, Panel, StatusBadge } from "../../../components/dashboard-panel";
import { BenchmarkModule } from "../../../components/benchmark-module";
import { dashboardModules } from "../../../lib/modules";
import { VisualInspection } from "../../../components/visual-inspection";
import {VisionResults} from "../../../components/vision-results";
import { IotMonitor } from "../../../components/iot-monitor";

export function generateStaticParams() {
  return dashboardModules.map(({ id }) => ({ module: id }));
}

export default async function ModulePage({ params }: { params: Promise<{ module: string }> }) {
  if(process.env.SEALGUARD_APPLICATION_MODE==="postgresql")redirect("/dashboard");
  const { module } = await params;
  const entry = dashboardModules.find(({ id }) => id === module);
  if (!entry) notFound();
  const live = ["condition-monitoring", "predictive-maintenance", "model-performance", "explainable-ai"].includes(module);

  return (
    <>
      <Breadcrumbs page={entry.name} />
      <header className="dashboard-header">
        <h1>{entry.name}</h1>
        <StatusBadge state={live || ["visual-inspection","digital-twin"].includes(module) ? "implemented" : "planned"} />
      </header>
      {module === "visual-inspection" ? <><VisualInspection /><VisionResults/></> : module === "digital-twin" ? <IotMonitor /> : live ? <BenchmarkModule module={module} /> : <div className="dashboard-panels">
        <Panel title="Module scope"><p>{entry.description}</p></Panel>
        <Panel title="Development prerequisite"><p>{entry.prerequisite}</p></Panel>
      </div>}
    </>
  );
}
