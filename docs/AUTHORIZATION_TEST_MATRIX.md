# Authorization regression matrix

| Surface | Required distinction | Existing/added evidence |
| --- | --- | --- |
| Workspaces/assets | Member vs outsider; allowed mutation roles | test_workspaces.py |
| Evidence/recommendations | Owner/admin/engineer/operator/viewer/outsider | test_acceptance_security.py |
| Sessions | Anonymous, expired, revoked, active | test_auth.py; test_auth_hardening.py |
| Account mutation | Cross-site origin; unknown privilege fields | test_auth.py; test_auth_hardening.py |
| Investigation/jobs | Configure/operate/read permissions and scoped IDs | test_alert_investigation.py; test_jobs.py |

Run PostgreSQL cases only against an isolated migrated database using
SEALGUARD_TEST_DATABASE_URL. Missing database configuration produces explicit
skips and cannot be counted as authorization acceptance. This matrix references
test scope; it does not claim exhaustive penetration coverage.

2026-12-18 targeted actual PostgreSQL run: 14 passed in 29.65 seconds across
test_auth_hardening, test_auth, test_workspaces and test_acceptance_security.
