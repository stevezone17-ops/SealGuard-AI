# Frontend data performance

Queries and charts retain the backend page limits. The sensor explorer requests at most 200 points, refreshes every two seconds and aborts on selection changes or unmount. A comparison adds one bounded query. Rendering displays at most 200 samples per plot. Workspace search and sorting operate only on the returned page. Performance measurements will be recorded in the final engineering report; these limits are configuration rather than measured throughput.
