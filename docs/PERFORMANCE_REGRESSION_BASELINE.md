# Reproducible performance baseline

Run from the repository root:

```powershell
backend/.venv/Scripts/python.exe -m ml.explainability.security_performance
backend/.venv/Scripts/python.exe -m ml.explainability.performance --output-directory phase9-security
```

With SEALGUARD_TEST_DATABASE_URL set privately to an isolated migrated
`sealguard_phase9_` database, run `python -m app.evaluation.network_trial` from
backend. Port8220 must be free. The harness owns the server lifecycle and requests
graceful shutdown; it does not kill existing processes. Benchmark outputs remain
under ignored data/phase9-security. Preserve runtime versions and identical input
rows before comparing. Cache-disabled trials provide the same-code reference.

Do not turn these single-machine timings into universal CI timing assertions.
Numerical equality, bounded resources, hash verification and controlled errors
are regression invariants. True process-cold behavior and browser/network failure
handling require separate tests; do not relabel warmed timings as cold starts.
