# Data preprocessing

From the repository root, after installing `ml/requirements.txt`:

```sh
python -m ml.pipeline download hydraulic ai4i
python -m ml.pipeline validate hydraulic ai4i
python -m ml.pipeline explore hydraulic ai4i
python -m ml.pipeline preprocess hydraulic ai4i
python -m ml.pipeline status
```

`python -m ml.pipeline run hydraulic ai4i` runs the same stages. On Windows
use the project Python at `backend/.venv/Scripts/python.exe` or run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/run-data-pipeline.ps1
backend/.venv/Scripts/python.exe -m ml.pipeline status
```

For a visual category imported from the publisher, run
`python -m ml.pipeline run mvtec`. Each stage writes under the configured
data root. Quality and EDA reports go into `reports`. Preprocessed CSV
features, separate target files, visual NPZ batches and split metadata
go into `processed/<dataset>`. Use `split.json` to map each record to a
partition and verify the source and assignment hashes. Use
`python -m ml.datasets.split DATASET --seed 42` to explicitly set a seed.

`GET /api/v1/datasets/status` reads local manifests and returns per-dataset
stage status, record count and readiness. The dashboard displays the same
state. Prepared means the data pipeline completed for that local dataset.
See the [feature guide](FEATURE_ENGINEERING.md),
[image guide](IMAGE_PREPROCESSING.md) and [split policy](DATA_LEAKAGE_PREVENTION.md).
