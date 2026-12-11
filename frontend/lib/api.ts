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

export async function getSystemStatus(): Promise<SystemStatus | null> {
  try {
    const base = process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000";
    const url = new URL("/api/v1/status", base);
    if (!["http:", "https:"].includes(url.protocol)) return null;
    const response = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(2500) });
    if (!response.ok) return null;
    const value: unknown = await response.json();
    return isStatus(value) ? value : null;
  } catch {
    return null;
  }
}
