# Historical analytics interface

History tables expose model/job kind, asset identifier where present, timestamp, state and complete result details. Filtering is bounded to the current server page; unavailable fields are not guessed. Prediction, inspection, job, alert and telemetry sources remain distinct. No synthetic trend or unsupported cumulative fleet KPI is rendered.

Workspace authorization is enforced by backend queries and same-origin session routes. Export is a local representation of the authorized visible page. The interface has no scheduled reporting, PDF backend or cross-workspace aggregation. Those remain unavailable.
