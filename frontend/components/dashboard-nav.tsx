"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { dashboardModules } from "../lib/modules";

const links = [
  { name: "Overview", href: "/dashboard" },
  ...dashboardModules.map(({ id, name }) => ({ name, href: `/dashboard/${id}` })),
];

export function DashboardNav() {
  const pathname = usePathname();
  return (
    <nav aria-label="Dashboard modules" className="dashboard-nav">
      {links.map(({ name, href }) => (
        <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined}>
          {name}
        </Link>
      ))}
    </nav>
  );
}
