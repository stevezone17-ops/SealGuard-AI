import Link from "next/link";
import { Navigation, repository } from "../components/navigation";

const capabilities = [
  ["Visual inspection", "Flag visible surface anomalies for a technician to review."],
  ["Condition monitoring", "Assess documented hydraulic subsystem faults from synchronized signals."],
  ["Predictive maintenance", "Evaluate maintenance decision support against longitudinal evidence."],
  ["Digital twin", "Explore hydraulic scenarios with explicitly labeled simulation outputs."],
  ["Explainable AI", "Show the image regions or signals behind a model output."],
  ["Reporting", "Keep inspection evidence, operating context and engineering review together."],
];

export default function Home() {
  return (
    <>
      <Navigation />
      <main id="main-content">
        <section className="landing-hero">
          <div className="shell hero-grid">
            <div>
              <p className="eyebrow">Seal inspection / Hydraulic systems</p>
              <h1>Industrial sealing intelligence</h1>
              <p className="hero-description">
                An engineering platform for investigating seal defects and hydraulic system condition.
              </p>
              <div className="mt-7 flex flex-wrap gap-4">
                <Link className="primary-action" href="/dashboard">Open dashboard <span aria-hidden="true">↗</span></Link>
                <a className="secondary-action" href="#research">Research approach</a>
              </div>
            </div>
            <figure className="schematic">
              <div className="schematic-heading">
                <span>O-ring inspection</span><span>Concept diagram</span>
              </div>
              <div className="schematic-field" aria-hidden="true">
                <div className="crosshair horizontal" /><div className="crosshair vertical" />
                <div className="seal-outline" /><div className="region-outline" />
                <span className="diagram-note">Surface review region</span>
              </div>
              <figcaption>Controlled lighting and repeatable positioning support consistent surface review.</figcaption>
            </figure>
          </div>
        </section>

        <section className="shell landing-section two-column" id="problem">
          <div>
            <p className="eyebrow">Engineering problem</p>
            <h2>Visible defects and system faults require different evidence</h2>
          </div>
          <div className="body-copy">
            <p>Seals retain fluid and pressure. Abrasion, cuts, cracks and deformation can affect performance. Controlled images can reveal surface irregularities, while hydraulic signals can indicate changes elsewhere in the system.</p>
            <p>SealGuard AI keeps those workflows distinct. Phase 1 establishes the research and architecture, with a live dashboard for service status.</p>
          </div>
        </section>

        <section className="landing-band" id="architecture">
          <div className="shell landing-section">
            <h2>System architecture</h2>
            <ol className="architecture-flow">
              <li><strong>Next.js interface</strong><span>Landing and dashboard</span></li>
              <li><strong>FastAPI service</strong><span>Liveness and module status</span></li>
              <li><strong>Data and inference</strong><span>Planned processing and review</span></li>
            </ol>
            <p className="mt-5 text-sm text-[var(--muted)]">Python 3.12 · FastAPI · Next.js · TypeScript · Tailwind CSS</p>
          </div>
        </section>

        <section className="shell landing-section" id="capabilities">
          <p className="eyebrow">Planned modules</p>
          <h2>Inspection and monitoring capabilities</h2>
          <div className="capabilities">
            {capabilities.map(([title, description]) => (
              <article key={title}><h3>{title}</h3><p>{description}</p></article>
            ))}
          </div>
        </section>

        <section className="landing-band" id="research">
          <div className="shell landing-section two-column">
            <div>
              <h2>Research methodology</h2>
              <p className="mt-4 body-copy">Review public sources, audit dataset licenses, separate evaluation groups by physical specimen or run, and require reproducible results before making performance claims.</p>
            </div>
            <div>
              <h2>Development roadmap</h2>
              <ol className="mt-4 space-y-3 body-copy">
                <li><strong>Phase 1</strong> · Research, architecture and service foundation</li>
                <li><strong>Phases 2–5</strong> · Data preparation, inspection and condition benchmarks</li>
                <li><strong>Phases 6–10</strong> · Simulation, explainability and operational integration</li>
              </ol>
            </div>
          </div>
        </section>
      </main>
      <footer className="landing-footer">
        <div className="shell">
          <Link className="brand" href="/">SealGuard AI</Link>
          <p>Independent portfolio project by Steven Mathew Binu. No affiliation with Trelleborg.</p>
          <a href={repository}>GitHub repository</a>
        </div>
      </footer>
    </>
  );
}
