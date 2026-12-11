import type { SystemStatus } from "../lib/api";

export function ServiceStatus({ status }: { status: SystemStatus | null }) {
  if (!status) {
    return <p className="service-label unavailable" role="alert">Backend unavailable. Check the API service and reload this page.</p>;
  }
  return <p className="service-label connected" role="status">API connected</p>;
}
