# Dashboard user guide

Choose research mode for benchmark models and simulated telemetry, or PostgreSQL mode for authenticated records. The toolbar identifies the active mode. In database mode, sign in, select a workspace, and use its module links. Account and workspace administration remain at /dashboard.

Executive overview counts the entire authorized workspace, with actor-scoped job totals. Asset fleet searches, sorts, filters recorded conditions and pages on the server. Open Asset details for metadata, components, sensor setup, latest stored readings, snapshots and associated histories. Historical readings retain timestamps, units, quality and provenance; an absent association is not inferred.

Historical telemetry and digital twin history select an asset. Choose a sensor and optional local date bounds, then compare another sensor on its own labeled axis. Chart style toggles line/area; visible sample and earlier/later controls stay within the returned bounded history. Reference thresholds show their actual recording time and source, and only configuration roles can append changes. They are distinct from frozen research alert rules.

Maintenance work orders support authorized assignment, priority, scheduling, notes, completion and activity. Assigned operators can update allowed status/notes/completion fields; viewers cannot mutate. Scheduling is entered in the browser’s local timezone and stored as UTC. Closed/canceled records cannot reopen. These records do not generate physical maintenance instructions from synthetic alerts.

Prediction/inspection histories show actual stored metadata and associated asset identifiers where recorded. Reports and jobs display actor-scoped queue state. A worker can complete a queued report before cancellation; the interface refreshes after a rejected stale-state action. Visible CSV exports cover authorized returned records only, with formula-prefix protection. Printing uses browser print.

Research inspection supports genuine model heatmaps, masks, shared image zoom, overlay opacity and an actual numeric inferno legend. Scores are not defect probabilities. The evaluated domain is MVTec AD metal_nut, and rubber seals remain unvalidated. See the completion report for frozen benchmark limitations.

The review preview is started with scripts/start-dashboard-review.ps1 after configuring the authorized database URL. It pauses the embedded job worker and uses ports 3190/8190 by default. Follow the [human accessibility checklist](PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md); automated keyboard checks do not count as human review. See [performance measurements](FRONTEND_PERFORMANCE_BENCHMARK.md) for reproduced Phase 6 comparisons, including observed regressions and limitations.
