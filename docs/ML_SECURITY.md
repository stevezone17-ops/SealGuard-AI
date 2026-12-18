# Model security

Only administrator-managed registry identifiers are accepted. Tabular artifacts
are SHA-256 checked then loaded from the verified byte buffer. Visual checkpoint
loading now follows the same pattern, removing a hash-to-deserialization path
replacement race. PyTorch uses weights_only=True and CPU mapping at load time.
Model directories must remain outside untrusted users' write access.

joblib is executable deserialization of trusted artifacts; a digest supplied by
an attacker does not make a pickle safe. No uploaded model files are supported.
Torch2.8.0 was replaced by Torch2.13.0/torchvision0.28.0. The updated vision
manifest audit reports zero known advisories. One frozen PatchCore train/good
sample had zero score/field difference across runtimes (checked tolerance
rtol1e-5/atol1e-6); six targeted software tests passed. This is limited runtime
compatibility evidence, not a fresh held-out scientific benchmark evaluation.
Weights-only loading remains defense in depth, not a universal security guarantee.
