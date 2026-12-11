import type { ReactNode } from "react";
import { Navigation } from "../../components/navigation";
import { DashboardNav } from "../../components/dashboard-nav";

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <Navigation />
      <div className="shell dashboard-layout">
        <aside><DashboardNav /></aside>
        <main id="main-content" className="dashboard-main">{children}</main>
      </div>
    </>
  );
}
