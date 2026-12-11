import { Navigation } from "../../components/navigation";
import { ServiceStatus } from "../../components/service-status";
import { getSystemStatus } from "../../lib/api";

export default async function Dashboard() {
  const status = await getSystemStatus();
  return (
    <>
      <Navigation />
      <main className="shell py-12">
        <h1 className="mb-4 text-3xl font-bold">System overview</h1>
        <ServiceStatus status={status} />
      </main>
    </>
  );
}
