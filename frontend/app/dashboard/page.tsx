import { Breadcrumbs, Panel, StatusBadge } from "../../components/dashboard-panel";
import { ServiceStatus } from "../../components/service-status";
import { getSystemStatus } from "../../lib/api";

const datasets = [
  ["UCI hydraulic", "Source and license reviewed"],
  ["MVTec AD", "Source and noncommercial terms reviewed"],
  ["AI4I 2020", "Source and license reviewed"],
  ["Original O-ring images", "Collection protocol drafted"],
];

export default async function Dashboard() {
  const status = await getSystemStatus();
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
          <table>
            <caption className="sr-only">Research readiness by dataset</caption>
            <thead><tr><th scope="col">Dataset</th><th scope="col">Readiness</th></tr></thead>
            <tbody>
              {datasets.map(([name, state]) => (
                <tr key={name}><th scope="row">{name}</th><td>{state}</td></tr>
              ))}
            </tbody>
          </table>
        </Panel>
      </div>
    </>
  );
}
