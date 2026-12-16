import Link from "next/link";
export function AuthBrand(){return <aside className="auth-brand">
  <Link className="auth-wordmark" href="/" aria-label="SealGuard AI home"><span aria-hidden="true">◈</span> SealGuard <b>AI</b></Link>
  <div className="auth-story"><p className="auth-kicker">ENGINEERING WORKSPACE</p><h2>Industrial intelligence.<br/><span>Engineered for reliability.</span></h2>
  <p>Monitor industrial assets, explore predictive maintenance insights and investigate visual anomalies through a unified engineering workspace.</p>
  <figure className="auth-diagram"><svg viewBox="0 0 560 230" role="img" aria-labelledby="hydraulic-title"><title id="hydraulic-title">Conceptual hydraulic circuit connecting a pump, control valve and actuator</title>
    <g fill="none" stroke="currentColor" strokeWidth="2"><path d="M70 173V95h105m85 0h95V55h95v105H260m-85 0H70v30h105"/><circle cx="70" cy="95" r="26"/><path d="m58 107 12-28 12 28zM175 70h85v50h-85zM175 145h85v30h-85zM190 110l50-30m-5 0h10v10M355 35h95v40h-95zM405 35V15m-20 0h40M190 175v25h-50v-10m-15 10h80"/><circle cx="310" cy="95" r="5"/><path strokeDasharray="4 5" d="M310 90V20H70v49"/></g>
    <g fill="currentColor" fontFamily="monospace" fontSize="11"><text x="37" y="142">PUMP</text><text x="175" y="140">CONTROL VALVE</text><text x="359" y="100">ACTUATOR</text><text x="305" y="220">CONCEPTUAL CIRCUIT / 01</text></g>
  </svg><figcaption>System connections, made visible. Illustrative schematic.</figcaption></figure>
  <ul className="auth-features"><li>Predictive maintenance analytics</li><li>Industrial digital twin</li><li>Visual anomaly detection</li><li>Intelligent asset monitoring</li></ul></div>
  <p className="auth-brand-foot">SEALGUARD AI <span>Industrial engineering research</span></p>
</aside>;}
