# Threat model

Scope: browser, Next proxies, FastAPI, PostgreSQL, SQLite, MQTT, background jobs,
frozen tabular/visual models and local deployment. Reviewed 2026-12-18.

| Boundary | STRIDE threats / abuse case | Existing controls | Residual risk / verification |
| --- | --- | --- | --- |
| Browser → proxy/API | Spoofing, CSRF, reflected content, credential guessing | HttpOnly SameSite session, origin checks, bounded login budget, React escaping | Missing explicit frontend headers; process-local limiter; verify malformed authentication inputs |
| Session → workspace | Elevation, record enumeration, tampering | Membership and role checks, scoped SQLAlchemy queries | Exercise every mutation with wrong workspace and insufficient role |
| API → database | Injection, disclosure, availability | Parameterized ORM, secret URL, statement timeout, bounded pool | TLS and least-privilege deployment accounts require operator configuration |
| Publisher → broker → ingestion | Spoofing, replay, cross-asset publishing, flooding | Authenticated local broker, 4096-byte cap, schema and topic checks, bounded deduplication | No topic ACL or external TLS configuration; never expose current broker publicly |
| Image → decoder/model | Decoder exploit, decompression bomb, inference exhaustion | Byte/pixel caps, restricted formats, single inspection gate | Pillow advisory findings; hostile decoder cases need regression coverage |
| Artifact → inference | Tampered pickle, substituted model, misleading evidence | Fixed registry and SHA-256, restricted identifiers; torch weights-only | Trusted local artifact directory is security-critical; hashes do not establish publisher identity |
| Job → report/audit | Repudiation, duplicate work, stale worker writes | Lease fencing, audit records, unique source keys | Recovery and restore experiments still required |
| CI → deployment | Dependency compromise, leaked secrets, mutable actions | Read-only workflow token, pinned package versions, ignored artifacts | Action tags mutable; Python advisories; no production readiness claim |

Attackers include unauthenticated clients, authenticated users of another workspace,
compromised publishers and an actor able to modify local artifacts. A compromised
host administrator is outside application containment. AI evidence is fallible;
operators must not treat explanations as causal diagnosis or safety authorization.
