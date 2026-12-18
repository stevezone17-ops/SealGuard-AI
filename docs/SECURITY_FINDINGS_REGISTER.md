# Security findings register

Initial assessment, 2026-12-18. Open items are not accepted release exceptions.
Severity below is engineering triage; scanner identifiers retain their own ratings.

| ID | Severity | Finding / evidence | Status / planned verification |
| --- | --- | --- | --- |
| SG9-01 | High | pip-audit reports 42 advisory records for backend Pillow 12.3.0, fixes list 13.0.0 | Open; upgrade both backend/ML pins and run real image regression; do not interpret advisory count as distinct exploitable bugs |
| SG9-02 | Medium | Password hash parser can raise on malformed stored hashes | Fixed; strict encoding validation and fail-closed derivation tested |
| SG9-03 | Medium | Profile/password schemas do not explicitly reject unknown fields | Fixed; mutation schemas forbid unknown fields; regression tested |
| SG9-04 | Medium | Authenticated MQTT clients have no topic ACL; transport is local plaintext | Open; restrict topics, test unauthorized publishes; external TLS remains deployment gate |
| SG9-05 | Medium | No explicit Next security response header configuration | Open; add compatible policy and browser checks |
| SG9-06 | Medium | Workflow actions use mutable version tags; Phase 9 triggers absent | Open; immutable refs and dependent-branch workflow coverage |
| SG9-07 | Medium | Login throttling is process-local | Open deployment limitation; require shared limiter before multi-instance release |
| SG9-08 | Medium | Cold scientific imports can exceed 15s proxy deadline under memory pressure | Open; bounded cold-start experiments and transparent failure handling |
| SG9-09 | High | Torch 2.8.0: nine advisory records, one without a listed fix | Open release blocker; compatible runtime and applicability review required |

Full resolved transitive Python inventory and per-assert static triage remain open. No clean
security assessment is implied. Human accessibility remains deferred; PRs 8 and 9
remain draft and unmerged. Public deployment is blocked pending unresolved risks.
