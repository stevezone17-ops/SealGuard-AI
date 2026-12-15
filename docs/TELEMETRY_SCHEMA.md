# Telemetry schema

Version 1 uses a stable hydraulic asset identifier, run ID, sensor ID, canonical unit, timezone-aware event time normalized to UTC, sequence number and declared sampling rate. Ingestion time is assigned by the receiver. Each record identifies synthetic data or UCI replay. Missing values use explicit null and missing quality. Non-finite numbers and mismatched units fail validation. Keep outliers for monitoring rather than classifying them as structurally invalid.
