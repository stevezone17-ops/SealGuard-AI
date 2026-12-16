# Chart architecture

The bounded telemetry workload returns at most 200 points per query. Native responsive SVG is selected to avoid a new runtime dependency. ECharts offers larger streaming workloads and rich zoom but adds a substantial runtime; Recharts adds React chart abstractions; Visx supplies primitives requiring custom interactions. This implementation uses native SVG primitives, a bounded sample window and explicit Earlier/Later controls. No comparative library benchmark was performed.

Time positions use event timestamps. Null measurements break traces and rolling averages. Means and extrema derive solely from observed values. Each comparison has an independent labeled unit axis. Recorded alert timestamps appear as vertical markers. Optional threshold overlays must be passed from a documented source; no invented default threshold is applied. Full timestamps and observed values are available in the expandable table.

Wheel and drag zoom are not implemented; native controls provide keyboard windowing and panning. There is no interpolation. Test datasets remain outside Git.
