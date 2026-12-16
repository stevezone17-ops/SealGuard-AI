# Industrial reporting workspace

Prediction, inspection and job history use authenticated PostgreSQL endpoints. Search, asset/model selection and inclusive date filters apply to the bounded returned page. Source records remain expandable. CSV export contains only records already authorized and returned to the browser, preserves raw result metadata and protects spreadsheet formula prefixes. It does not claim a complete-database export. Print opens the current workspace using browser print; no server PDF generator is claimed.

Report jobs use the existing actor-scoped queue API with unique idempotency keys. Refresh reads actual state, and queued jobs can be canceled through the supported API. Running jobs have no invented percentage or cancellation guarantee. Returned result metadata remains inspectable. A worker is required to process queued jobs.
