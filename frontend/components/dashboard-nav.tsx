"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { dashboardModules } from "../lib/modules";
import {useState} from "react";

const links = [
  { name: "Overview", href: "/dashboard" },
  ...dashboardModules.map(({ id, name }) => ({ name, href: `/dashboard/${id}` })),
];

export function DashboardNav() {
  const pathname = usePathname();
  const [collapsed,setCollapsed] = useState(false);
  return (
    <><button className="ui-button nav-toggle" type="button" aria-expanded={!collapsed}
      aria-controls="dashboard-links" onClick={()=>setCollapsed(!collapsed)}>Modules</button>
    <nav id="dashboard-links" aria-label="Dashboard modules" className="dashboard-nav" hidden={collapsed}>
      {links.map(({ name, href }) => (
        <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined}>
          {name}
        </Link>
      ))}
    </nav></>
  );
}
