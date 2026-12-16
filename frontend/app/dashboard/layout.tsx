import type { ReactNode } from "react";
import { Navigation } from "../../components/navigation";
import { DashboardNav } from "../../components/dashboard-nav";
import { DatabaseShell } from "../../components/database-shell";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { ApplicationToolbar } from "../../components/application-toolbar";

export default async function DashboardLayout({ children }: { children: ReactNode }) {
  if (process.env.SEALGUARD_APPLICATION_MODE === "postgresql") {
    const session = (await cookies()).get("sealguard_session")?.value;
    if (!session || !/^[A-Za-z0-9_-]{43}$/.test(session)) redirect("/account/login");
    const base = process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(new URL("/api/v1/auth/me",base),{
      cache:"no-store", headers:{Cookie:"sealguard_session="+session},
      signal:AbortSignal.timeout(5000),
    }).catch(()=>null);
    if (response?.status===401) redirect("/account/login");
    const user = response?.ok ? await response.json() : null;
    return <><Navigation/><main id="main-content" tabIndex={-1} className="shell dashboard-main">
      <ApplicationToolbar mode="database"/>
      {user ? <DatabaseShell email={user.email}>{children}</DatabaseShell> : <p>Application backend unavailable.</p>}
    </main></>;
  }
  return (
    <>
      <Navigation />
      <div className="shell dashboard-layout">
        <aside><DashboardNav /></aside>
        <main id="main-content" tabIndex={-1} className="dashboard-main"><ApplicationToolbar mode="research"/>{children}</main>
      </div>
    </>
  );
}
