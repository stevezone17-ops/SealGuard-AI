# Model security

Only administrator-managed registry identifiers are accepted. Tabular artifacts
are SHA-256 checked then loaded from the verified byte buffer. Visual checkpoint
loading now follows the same pattern, removing a hash-to-deserialization path
replacement race. PyTorch uses weights_only=True and CPU mapping at load time.
Model directories must remain outside untrusted users' write access.

joblib is executable deserialization of trusted artifacts; a digest supplied by
an attacker does not make a pickle safe. No uploaded model files are supported.
Torch 2.8.0 advisories remain an open release blocker; weights-only loading is a
mitigation, not a declaration that all advisories are irrelevant. Upgrades must
preserve frozen inference outputs and attribution additivity before acceptance.
