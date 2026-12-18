# SealGuard AI

Phase 9 adds security hardening, isolated reliability experiments, production
coverage measurement and reproducible performance checks. See the
[Phase 9 engineering report](docs/PHASE_9_COMPLETION.md),
[security findings](docs/SECURITY_FINDINGS_REGISTER.md) and
[production readiness gaps](docs/PRODUCTION_READINESS_GAPS.md).
Dependent PRs remain draft/unmerged; human accessibility review is still deferred.
Phase 10 has not begun.

SealGuard AI is an independent industrial engineering portfolio project by Steven Mathew Binu. It has no affiliation with Trelleborg and uses public research and independently collected or licensed data.

Surface defects can affect sealing performance. Changes in hydraulic signals can indicate subsystem faults. SealGuard AI investigates the two problems with separate evidence, traceable data provenance and reproducible evaluation.

## Phase 1

The FastAPI service reports liveness and module status. The Next.js landing page and dashboard display the research context and live service status. Visual inspection, hydraulic monitoring, maintenance decision support, IoT, digital twins, explanations, alerts and reports are planned. See the [roadmap](docs/12_PROJECT_ROADMAP.md).

| Area | Technology |
| --- | --- |
| Interface | Next.js App Router, TypeScript, Tailwind CSS |
| API | Python 3.12, FastAPI, Pydantic, Uvicorn |
| Quality | Ruff, Pytest, ESLint, Playwright, Axe, GitHub Actions |

## Phase 2

The data pipeline acquires, validates and preprocesses public hydraulic and
predictive-maintenance datasets and supports manual import of a licensed
visual benchmark. The dashboard displays local manifest-backed readiness.

```powershell
backend/.venv/Scripts/python.exe -m pip install -r ml/requirements.txt
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/run-data-pipeline.ps1
backend/.venv/Scripts/python.exe -m ml.pipeline status
```

See the [acquisition guide](docs/DATASET_ACQUISITION_GUIDE.md),
[preprocessing commands](docs/DATA_PREPROCESSING_GUIDE.md) and
[engineering record](docs/PHASE_2_COMPLETION.md).

## Phase 3

The dashboard provides local predictions from frozen AI4I and supported
hydraulic benchmark models. It displays actual held-out performance and
available model explanations. Generate a local model registry using the
[training and evaluation guide](docs/ML_TRAINING_GUIDE.md). See the
[measured comparison](docs/MODEL_COMPARISON.md) and
[model limitations](docs/MODEL_LIMITATIONS.md).

## Windows quick start

Use Python 3.12 and Node.js 22 LTS. From the repository root, run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/setup.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/dev.ps1
```

Open the [landing page](http://127.0.0.1:3000), [dashboard](http://127.0.0.1:3000/dashboard) or [API documentation](http://127.0.0.1:8000/docs). The development script prints the startup result and log location. Press Ctrl+C to end the session.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/test.ps1 -BrowserChannel msedge
```

See the [development guide](docs/10_DEVELOPMENT_GUIDE.md) for manual Windows, Linux and macOS commands. Research begins with the [industrial overview](docs/02_INDUSTRIAL_RESEARCH.md) and [dataset assessment](docs/04_DATASET_RESEARCH.md). See the [architecture](docs/05_SYSTEM_ARCHITECTURE.md) and [Phase 1 milestone record](docs/PHASE_1_COMPLETION.md) for implementation and verification details.

See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md). Original project code is licensed under [MIT](LICENSE).
## Phase 4 visual inspection status

The dashboard includes image upload, original-image preview and visual anomaly
inspection backed by a local evaluated model. On a fresh checkout it reports
model unavailability. Four research models were evaluated on the official MVTec AD metal_nut split. See the benchmark report for measured performance and limitations.
See [the engineering record](docs/PHASE_4_COMPLETION.md) and
[Windows startup, training and evaluation commands](docs/VISION_TRAINING_GUIDE.md).

## Phase 5 industrial IoT

The Digital Twin dashboard displays simulated hydraulic telemetry, sensor
history and research alerts. From the repository root, run
`.\scripts\setup.ps1` and `.\scripts\run-iot.ps1`, then open
http://127.0.0.1:3000/dashboard/digital-twin.
The optional local MQTT broker uses Docker Compose and environment credentials.
See the [development guide](docs/IOT_DEVELOPMENT_GUIDE.md) and
[engineering report](docs/PHASE_5_COMPLETION.md).

## Phase 6 PostgreSQL application

The PostgreSQL mode adds accounts, workspace permissions, persistent asset
and telemetry records, inspection history, maintenance and background jobs.
Configure the local database and opt into the authenticated frontend using
the [backend development guide](docs/BACKEND_DEVELOPMENT_GUIDE.md).
The earlier research dashboard remains available in SQLite mode.

## Phase 7 industrial dashboard

Phase 7 adds a shared dark design system, explicit application modes, database-wide workspace summaries, server-paginated fleet search, timestamped telemetry charts, conceptual hydraulic component inspection, frozen model comparisons, visual inspection controls, operational maintenance workflows and authorized history exports.

See the [dashboard guide](docs/DASHBOARD_USER_GUIDE.md), [design system](docs/DESIGN_SYSTEM.md), [performance benchmark](docs/FRONTEND_PERFORMANCE_BENCHMARK.md) and [engineering report](docs/PHASE_7_COMPLETION.md). The report identifies incomplete acceptance criteria and scientific limits. The evaluated visual domain remains MVTec AD metal_nut; rubber seal detection is unvalidated.

Phase 7 final acceptance adds dedicated authenticated module/asset pages, server-side fleet pagination and aggregates, maintenance assignment/scheduling/activity, versioned sensor chart references, area/comparison controls and exact model heatmap-scale metadata. The reproduced Phase 6 comparison includes browser working-set and JS heap snapshots; measured regressions and sample limitations are documented. Human accessibility review remains pending (user response: not performed yet), so PR #8 stays draft. See the [final completion report](docs/PHASE_7_COMPLETION.md) and [human checklist](docs/PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md).

## Phase 8 development

Scoped frozen-model explanations, bounded diagnostic evidence, transparent priorities, human-reviewed recommendations and in-app notifications are implemented on the dependent Phase8 branch. See [verification and acceptance gaps](docs/PHASE_8_COMPLETION.md) and [actual measurements](docs/XAI_PERFORMANCE_BENCHMARK.md). Supported Phase8 research acceptance is documented below; Phase7 human review remains pending. No physical diagnosis or production-readiness claim is made.

Phase8 final acceptance adds frozen independent scenario comparison, audited hysteresis/escalation/investigation, fresh multi-source recommendation adapters, class-specific hydraulic attribution, graphical global explanations, role/concurrency tests and bounded new benchmarks. Negative detection/stability findings and cold-start limits remain explicit. See the [final acceptance appendix](docs/PHASE_8_COMPLETION.md#final-acceptance-four-additional-milestones). PR8/PR9 stay draft pending integration review; no Phase9 work is authorized.
