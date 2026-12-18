# Frontend reliability and security

The production build adds CSP, clickjacking denial, MIME-sniffing protection,
strict-origin referrers and disabled camera/microphone/geolocation permissions.
The framework identification header is removed. CSP permits inline bootstrap
scripts/styles required by the current static Next architecture. A nonce-based
policy remains a deployment improvement; inline-script protection is not complete.
HSTS must be enabled at the HTTPS deployment edge, not on loopback HTTP previews.

Production build, TypeScript and ESLint passed. Four desktop/mobile browser cases
passed for real response headers and recoverable503 login behavior. Initial
browser launch failed due to missing bundled Chromium; tests passed using the
installed Chrome channel. API proxy deadlines were retained; mutations are not
automatically retried, avoiding duplicate side effects.

Three fresh-process import/load/predict trials are recorded separately from warm
and browser timings. They are not HTTP or browser end-to-end latency. The prior
memory-pressure cold-import timeout remains relevant under constrained hardware.
Actual import/load/predict times:5424.62/3312.70/3226.37ms; full process wall
times:6005.94/3818.11/3807.13ms. Three samples do not support percentile claims.
