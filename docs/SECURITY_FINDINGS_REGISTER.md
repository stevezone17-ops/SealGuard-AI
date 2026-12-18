# Security findings register

Initial assessment, 2026-12-18. Open items are not accepted release exceptions.
Severity below is engineering triage; scanner identifiers retain their own ratings.

| ID | Severity | Finding / evidence | Status / planned verification |
| --- | --- | --- | --- |
| SG9-01 | High | pip-audit reports 42 advisory records for backend Pillow 12.3.0 | Fixed pins at 13.0.0; backend re-audit zero findings, image regression passed; advisory count does not mean distinct exploitable bugs |
| SG9-02 | Medium | Password hash parser can raise on malformed stored hashes | Fixed; strict encoding validation and fail-closed derivation tested |
| SG9-03 | Medium | Profile/password schemas do not explicitly reject unknown fields | Fixed; mutation schemas forbid unknown fields; regression tested |
| SG9-04 | Medium | Shared MQTT identity and local plaintext | Namespace ACL added; per-asset identities and external TLS remain deployment gates |
| SG9-05 | Medium | No explicit Next security response header configuration | Headers added and four browser tests passed; nonce-based CSP remains a deployment improvement |
| SG9-06 | Medium | Workflow actions use mutable version tags; Phase 9 triggers absent | Fixed immutable refs and Phase9 push / PR-to-Phase8 triggers; observed CI still required |
| SG9-07 | Medium | Login throttling is process-local | Open deployment limitation; require shared limiter before multi-instance release |
| SG9-08 | Medium | Cold scientific imports can exceed 15s proxy deadline under memory pressure | Open; bounded cold-start experiments and transparent failure handling |
| SG9-09 | High | Torch 2.8.0: nine advisory records | Upgraded Torch2.13.0/torchvision0.28.0; manifest re-audit zero known advisories; frozen sample score/field exact and six targeted tests passed |

Full dependency graph/signed provenance and per-assert static triage remain open;
a flat installed Python inventory was generated without local paths. No clean
security assessment is implied. Human accessibility remains deferred; PRs 8 and 9
remain draft and unmerged. Public deployment is blocked pending unresolved risks.
