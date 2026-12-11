import type { SystemStatus } from "../lib/api";

export function ServiceStatus({ status }: { status: SystemStatus | null }) {
  if (!status) {
    return <p role="alert">Backend unavailable. Check the API service and reload this page.</p>;
  }
  return <p role="status">API connected · v{status.api_version} · {status.environment}</p>;
}
