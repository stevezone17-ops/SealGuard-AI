# Frontend performance benchmark

Local production Next.js server and same-machine FastAPI, Microsoft Edge desktop and Pixel 7 emulation. Five sequential navigations per project; cache state uncontrolled. No network/CPU throttling. Percentiles use inclusive linear interpolation. These are local bounded observations, not field performance guarantees.

| Browser | n | DCL median ms | Load median ms | Load p95 ms | Requests range | Transfer bytes range | Current JS heap bytes |
|---|---|---|---|---|---|---|---|
| desktop | 5 | 44.7 | 47.2 | 445.6 | 27–28 | 19290–187033 | 10456840 |
| mobile | 5 | 108.5 | 109.6 | 260.8 | 28–28 | 19694–187036 | 10580396 |

CDP reports current JS heap only. Total browser resident memory and peak heap are unavailable. Resource transfer values include browser cache effects and are not total uncompressed asset sizes.

| Chart project | n | Action-to-two-frames median ms | p95 ms |
|---|---|---|---|
| desktop | 5 | 50.1 | 65.2 |
| mobile | 5 | 68.6 | 78.0 |

Production static chunk inventory: 12 JavaScript files, 643,302 raw bytes, 201,094 bytes when individually gzip-compressed for inventory comparison. This is the complete emitted chunk inventory, not a route first-load download measurement.

Chart measurements include automation and frame scheduling for five native sample-window changes over actual bounded local simulator history. They do not measure maximum streaming throughput. Baseline timing and comparable browser memory were not captured, so before/after performance deltas are unavailable. Raw chart observations remain in ignored data/phase7-final-verified; navigation observations are in data/phase7-overview-desktop and data/phase7-overview-mobile.
