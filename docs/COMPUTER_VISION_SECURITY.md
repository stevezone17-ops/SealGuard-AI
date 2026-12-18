# Image-processing security

Backend and ML Pillow pins are upgraded from 12.3.0 to 13.0.0. The patched backend
requirements audit returns zero known advisory records on 2026-12-18; this is
not a guarantee against unknown decoder vulnerabilities. Torch remains open.

Uploads are restricted to JPEG/PNG/WebP with a 5 MiB streaming cap, four-million
pixel cap before decode and one concurrent inference gate. Invalid/truncated
images produce controlled errors; original uploads are not persisted. Regression
tests exercise truncated/non-image input, byte/pixel caps, actual synthetic
checkpoint inference and artifact tampering after the Pillow upgrade.

2026-12-18 image/schema/integrity run: 4 passed, 1 ACL-broker case skipped,
31.53 seconds. ACL cases are executed separately against the real broker.
This is software verification; it adds no scientific validation for rubber seals.
