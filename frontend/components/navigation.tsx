import Link from "next/link";

export const repository = "https://github.com/stevezone17-ops/SealGuard-AI";

export function Navigation() {
  return (
    <header className="topbar">
      <nav className="shell" aria-label="Primary">
        <Link className="brand" href="/">SealGuard AI</Link>
        <div className="flex flex-wrap gap-4">
          <Link href="/dashboard">Dashboard</Link>
          <a href={repository}>GitHub</a>
        </div>
      </nav>
    </header>
  );
}
