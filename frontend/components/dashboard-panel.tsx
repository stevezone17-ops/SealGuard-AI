import Link from "next/link";
import type { ReactNode } from "react";

export function Breadcrumbs({ page }: { page: string }) {
  return (
    <nav className="breadcrumbs" aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-2">
        <li><Link href="/">SealGuard AI</Link></li>
        <li aria-hidden="true">/</li>
        {page !== "Overview" && <li><Link href="/dashboard">Overview</Link></li>}
        {page !== "Overview" && <li aria-hidden="true">/</li>}
        <li aria-current="page">{page}</li>
      </ol>
    </nav>
  );
}

export function Panel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="panel">
      <h2 className="mb-3 text-base font-bold">{title}</h2>
      {children}
    </section>
  );
}

export function StatusBadge({ state }: { state: "implemented" | "planned" }) {
  return <span className={`status-badge ${state}`}>{state === "implemented" ? "Implemented" : "Planned"}</span>;
}
