# Data pipeline architecture

Python 3.12 runs the offline data pipeline independently of the web services.
Install the Phase 2 dependencies with `python -m pip install -r ml/requirements.txt`.
From the repository root run `python -m pytest ml/tests` and `python -m ruff check ml`.

Set `SEALGUARD_DATA_ROOT` to relocate data. The default is the repository's
`data` directory. Raw sources, archives, interim products, processed artifacts
and reports are local. The Git-tracked registry and manifest schema describe
expected inputs. Runtime manifests under `reports` describe observed inputs.

Acquisition should preserve publisher bytes. Validation records defects and
warnings before preprocessing. Splits assign immutable sample identifiers before
fitting preprocessing transformations. Reports can then summarize readiness.
