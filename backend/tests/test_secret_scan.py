import importlib.util
from pathlib import Path


def test_credential_scan_reports_location_without_value():
    path = Path(__file__).resolve().parents[2] / "scripts/scan-tracked-secrets.py"
    specification = importlib.util.spec_from_file_location("secret_scan", path)
    scanner = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(scanner)
    synthetic = "gh" + "p_" + "A" * 36
    report = scanner.findings(("header\n" + synthetic).encode())
    assert report == [{"rule": "github-token", "line": 2}]
    assert synthetic not in str(report)
    assert scanner.findings(b"password_file /tmp/sealguard.passwd") == []
