# Dataset acquisition

Use Python 3.12. From the repository root, install the pinned direct
dependencies with `python -m pip install -r ml/requirements.txt`.
On Windows, the scripts use the environment created by `scripts/setup.ps1`.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/setup.ps1
backend/.venv/Scripts/python.exe -m pip install -r ml/requirements.txt
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/download-datasets.ps1
```

On Linux and macOS:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r ml/requirements.txt
python -m ml.pipeline download hydraulic ai4i
```

The default storage root is `data`. Set `SEALGUARD_DATA_ROOT` in both the
pipeline and API environments to use another directory. Retain publisher
archives and extracted bytes, with roughly 634 MB observed for the two
UCI inputs together. Budget at least 1 GB locally for both inputs plus
local outputs and more for later visual data.

If HTTPS access fails, check the network and system trust configuration.
Use the publisher links in the [registry](DATASET_REGISTRY.md) to download
manually using verified HTTPS. Extract the hydraulic files flat under
`raw/hydraulic` and AI4I's CSV under `raw/ai4i`. Store the original archive
as `source.zip` in the appropriate directory, then rerun the download
command to inspect the local copy and record its checksums. The manifest
records observed hashes over the bytes received.

For visual data follow the [official import procedure](MVTEC_IMPORT.md).
Keep public and private dataset files outside Git.
