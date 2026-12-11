import Link from "next/link";

export const repository = "https://github.com/stevezone17-ops/SealGuard-AI";

export function Navigation() {
  return (
    <header className="topbar">
      <a className="skip-link" href="#main-content">Skip to content</a>
      <nav className="shell" aria-label="Primary">
        <Link className="brand" href="/">SealGuard AI</Link>
        <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
          <Link href="/#architecture">Architecture</Link>
          <Link href="/#research">Research</Link>
          <Link href="/dashboard">Dashboard</Link>
          <a href={repository}>GitHub</a>
        </div>
      </nav>
    </header>
  );
}
