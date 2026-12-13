# Reproduce the model experiments

From the repository root, install dependencies and prepare both UCI
datasets as described in the [Phase 2 guide](DATA_PREPROCESSING_GUIDE.md).
Then run on Windows:

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r ml/requirements-models.txt
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/train-models.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/evaluate-models.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/dev.ps1
```

The combined command is `powershell.exe -NoProfile -ExecutionPolicy
RemoteSigned -File scripts/run-ml-pipeline.ps1` on a single line.

On Linux and macOS, use the Phase 2 Python environment and run:

```sh
python -m pip install -r ml/requirements-models.txt
python -m ml.experiments.baseline
for dataset in ai4i hydraulic; do
  python -m ml.training.classifiers "$dataset" || exit 1
  python -m ml.training.anomaly "$dataset" || exit 1
  python -m ml.training.selection "$dataset" || exit 1
done
python -m ml.evaluation.robustness
python -m ml.evaluation.calibration
python -m ml.evaluation.explain
python -m ml.experiments.finalize freeze
python -m ml.experiments.finalize evaluate
python -m ml.evaluation.plots
```

A local evaluated registry is immutable under these commands. For a
separately authorized experiment, copy the Phase 2 raw, processed and
report inputs to a separate data root with no existing model registry.
