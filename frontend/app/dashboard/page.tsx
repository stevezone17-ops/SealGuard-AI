import { Breadcrumbs, Panel, StatusBadge } from "../../components/dashboard-panel";
import { ServiceStatus } from "../../components/service-status";
import { getDatasetStatus, getSystemStatus } from "../../lib/api";

const datasetNames: Record<string, string> = {
  hydraulic: "UCI hydraulic",
  mvtec: "MVTec AD",
  ai4i: "AI4I 2020",
  oring: "Original O-ring images",
};

const readinessLabels = {
  ready: "Prepared",
  pending: "Preparation pending",
  failed: "Validation failed",
  unavailable: "Unavailable",
};

export default async function Dashboard() {
  if(process.env.SEALGUARD_APPLICATION_MODE==="postgresql")return null;
  const [status, datasets] = await Promise.all([getSystemStatus(), getDatasetStatus()]);
  return (
    <>
      <Breadcrumbs page="Overview" />
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">Project workspace</p>
          <h1>System overview</h1>
        </div>
        <ServiceStatus status={status} />
      </header>
      <div className="dashboard-panels">
        <Panel title="System information">
          <dl className="system-details">
            <div><dt>API version</dt><dd>{status?.api_version ?? "Unavailable"}</dd></div>
            <div><dt>API environment</dt><dd>{status?.environment ?? "Unavailable"}</dd></div>
            <div><dt>Application</dt><dd>SealGuard AI</dd></div>
          </dl>
        </Panel>
        <Panel title="Research context">
          <ul className="space-y-2 text-sm">
            <li>Research models retain their frozen benchmark evaluation protocols.</li>
            <li>Live hydraulic telemetry is simulated or explicitly labeled benchmark replay.</li>
            <li>Authenticated workspaces provide persisted operational records.</li>
            <li>Rubber seal defect detection and physical industrial deployment remain unvalidated.</li>
          </ul>
        </Panel>
      </div>
      <div className="dashboard-panels dashboard-tables">
        <Panel title="API module declarations">
          <p className="ui-muted">Legacy service declarations. Evaluated model availability is shown inside each research workspace.</p>
          {status ? (
            <table>
              <caption className="sr-only">Backend module readiness</caption>
              <thead><tr><th scope="col">Module</th><th scope="col">State</th></tr></thead>
              <tbody>
                {status.modules.map(module => (
                  <tr key={module.id}>
                    <th scope="row">{module.name}</th><td><StatusBadge state={module.state} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : <p>Module status requires a live backend connection.</p>}
        </Panel>
        <Panel title="Dataset readiness">
          {datasets ? (
            <table>
              <caption className="sr-only">Research readiness by dataset</caption>
              <thead><tr><th scope="col">Dataset</th><th scope="col">Readiness</th></tr></thead>
              <tbody>
                {datasets.map(dataset => (
                  <tr key={dataset.id}>
                    <th scope="row">{datasetNames[dataset.id] ?? dataset.id}</th>
                    <td>
                      <p>{readinessLabels[dataset.readiness]}{dataset.records === null ? "" :
                        ` · ${dataset.records.toLocaleString("en-US")} records`}</p>
                      <p className="mt-1 text-sm">{dataset.limitation}</p>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : <p>Dataset readiness requires a live backend connection.</p>}
        </Panel>
      </div>
    </>
  );
}
