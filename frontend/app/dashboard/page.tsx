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
        <Panel title="Development milestones">
          <ul className="space-y-2 text-sm">
            <li>Industrial research and dataset assessment documented</li>
            <li>System architecture and service contracts defined</li>
            <li>Landing page and dashboard foundation implemented</li>
          </ul>
        </Panel>
      </div>
      <div className="dashboard-panels dashboard-tables">
        <Panel title="Module status">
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
