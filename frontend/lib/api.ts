export type ModuleStatus = {
  id: string;
  name: string;
  state: "implemented" | "planned";
};

export type SystemStatus = {
  api_version: string;
  environment: "development" | "test" | "production";
  modules: ModuleStatus[];
};

function isModule(value: unknown): value is ModuleStatus {
  return typeof value === "object" && value !== null &&
    "id" in value && typeof value.id === "string" &&
    "name" in value && typeof value.name === "string" &&
    "state" in value && (value.state === "implemented" || value.state === "planned");
}

function isStatus(value: unknown): value is SystemStatus {
  return typeof value === "object" && value !== null &&
    "api_version" in value && typeof value.api_version === "string" &&
    "environment" in value && ["development", "test", "production"].includes(String(value.environment)) &&
    "modules" in value && Array.isArray(value.modules) && value.modules.every(isModule);
}

async function getApiValue(path: string): Promise<unknown> {
  try {
    const base = process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000";
    const url = new URL(path, base);
    if (!["http:", "https:"].includes(url.protocol)) return null;
    const response = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(2500) });
    if (!response.ok) return null;
    return await response.json();
  } catch {
    return null;
  }
}

export async function getSystemStatus(): Promise<SystemStatus | null> {
  const value = await getApiValue("/api/v1/status");
  return isStatus(value) ? value : null;
}

export type DatasetStatus = {
  id: string;
  version: string;
  readiness: "unavailable" | "pending" | "ready" | "failed";
  records: number | null;
  limitation: string;
};

function isDataset(value: unknown): value is DatasetStatus {
  return typeof value === "object" && value !== null &&
    "id" in value && typeof value.id === "string" &&
    "version" in value && typeof value.version === "string" &&
    "readiness" in value && ["unavailable", "pending", "ready", "failed"].includes(String(value.readiness)) &&
    "records" in value && (value.records === null ||
      (typeof value.records === "number" && Number.isSafeInteger(value.records) && value.records >= 0)) &&
    "limitation" in value && typeof value.limitation === "string";
}

export async function getDatasetStatus(): Promise<DatasetStatus[] | null> {
  const value = await getApiValue("/api/v1/datasets/status");
  return Array.isArray(value) && value.every(isDataset) ? value : null;
}
