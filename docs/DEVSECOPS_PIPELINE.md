# DevSecOps pipeline

Phase 9 push and PR-to-Phase 8 events now run quality gates. Existing PRs 8/9 are not
retargeted. All action references use40-character commit hashes resolved from
their v6tags on2026-12-18. Workflow permission remains contents:read.

The security job runs native npm audit, separate pinned Python manifest audits,
high-severity/high-confidence Bandit gating and frontend CycloneDX SBOM output.
Full local Bandit results retain low/medium findings for manual triage; the high
severity gate does not mean zero static findings. Python and frontend package
inventories are generated locally without secrets or local paths. Container image
digest pinning/scanning and signed artifact provenance remain deployment gaps.

Backend CI installs reproducible Hypothesis/coverage tools and measures branch
coverage. PostgreSQL CI includes new session/property/metrics regression cases.
Real Mosquitto CI includes unauthorized-topic tests. Final push and PR run results
must be observed before claiming CI completion.
