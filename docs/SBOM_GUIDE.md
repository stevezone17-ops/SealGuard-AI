# SBOM and scan reproduction

From the repository root, with trusted network access:

```powershell
backend/.venv/Scripts/python.exe -m venv data/phase9-security/tools
data/phase9-security/tools/Scripts/python.exe -m pip install --use-feature=truststore pip-audit bandit
data/phase9-security/tools/Scripts/python.exe scripts/security-inventory.py --scanner-python data/phase9-security/tools/Scripts/python.exe
```

Use the existing frontend installation matching package-lock.json (`npm ci` when
needed). The collector records UTC time, manifest hashes, return codes, raw JSON
digests, npm CycloneDX SBOM, native npm audit, Python requirements audits and Bandit
source analysis. Outputs stay in ignored `data/phase9-security`. It never reads
environment variables or database contents into reports. Python requirements
audits include nested ML/vision requirements, but `--no-deps` is not a complete
resolved transitive Python SBOM. That gap remains explicitly open. Generate and
review a resolved environment inventory before any deployment. Linux conditional
dependencies also require Linux CI verification.

Do not use trusted-host flags, disabled TLS checks or untrusted custom registries
to overcome scan failures. Missing/invalid outputs are failures, not zero findings.
