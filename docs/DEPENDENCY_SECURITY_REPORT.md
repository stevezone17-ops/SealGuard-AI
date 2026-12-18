# Dependency security report

Assessment date: 2026-12-18. Backend and ML use exact requirements pins;
frontend uses the committed npm lockfile. Exact pins improve reproducibility but
do not prevent known vulnerabilities or establish artifact authenticity.

Initial actual npm audit: zero known advisory records (484 dependency entries in
the first run). This means only that the queried registry returned none at that
time. Backend pip-audit reports 42 advisory records for Pillow 12.3.0; every record
lists 13.0.0 as a fix. Preserve raw JSON under ignored `data/phase9-security` and
triage against the image decoder entry points. ML/vision inventories and static
analysis were evaluated separately. Torch 2.8.0 has nine reported advisory records,
including PYSEC-2026-139 with no listed fixed version. This is an open release
blocker pending applicability review and a compatible patched-runtime evaluation.
Update: Torch2.13.0/torchvision0.28.0 replaced the affected runtime; re-audit of
the updated vision manifest returned zero known advisories. Frozen sample outputs
matched exactly and six targeted regression cases passed. Initial results above
are retained as provenance, not current unresolved findings.
The Windows model-specific pins xgboost/joblib returned no advisory records.
The scanner does not expand nested requirement includes in this mode; the base ML
requirements are therefore audited explicitly as a separate input.

Scanner installation initially failed certificate verification. Retrying pip with
`--use-feature=truststore` succeeded using Windows system trust. Certificate
verification was not disabled. Tooling is isolated in an ignored scanner venv.

Run `scripts/security-inventory.py` as documented in [SBOM guide](SBOM_GUIDE.md).
Exit 1 may mean findings, invalid scan output or unavailable tooling; inspect each
scan and stderr before interpreting results. Raw scanner evidence is not committed
because it is generated, potentially large and advisory-database dependent.
