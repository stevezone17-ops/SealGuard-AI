# Local model registry

Freeze with `python -m ml.experiments.finalize freeze`, then evaluate
with `python -m ml.experiments.finalize evaluate`. Both commands run
after development selection and calibration. Freeze records the source
and split identities, parameters, supported labels, feature schemas,
policy, timestamp and content hash. Held-out evaluation attaches measured
results to the frozen artifact. The final metrics must guide any future
work through a separately declared protocol.

The registry and artifacts live under `data/models` or the corresponding
configured data root. Install pinned model dependencies and use only
artifacts and registry metadata generated locally under trusted ownership.
A SHA-256 check detects mismatched bytes. Joblib deserialization can
execute code and requires trusting the origin of both files. The API
accepts no artifact uploads or filesystem paths.
