# Simulation evaluation

Run tests on a 40-second simulated clock with fault onset at second 5,
1 Hz sampling, one and four assets, and held-out seeds 127 and 241.
Rules were fixed before running the experiments. For each asset, match its
first qualifying alert at or after onset to the one injected incident.
Communication loss suppresses generation rather than modeling packet loss.
A telemetry-threshold alert cannot detect silence by itself.

Run the benchmark with `scripts/run-scenario.ps1`. Historical replay
supports one UCI hydraulic cycle and channel at a time. The replay preserves
original sampling intervals and labels its provenance. Replay timestamps
are rebased to the command start and are not original capture times.

For the reliability suite, install backend/requirements-iot-benchmark.txt
in the backend environment first. The experiment drives both event arrival
and watchdog scans with a deterministic virtual clock. The watchdog sees
only accepted measurements and elapsed time. Scenario metadata is used
afterward to match alerts. The separate `scripts/run-scenario.ps1 -Paced`
trial schedules a 60-second normal run at 36 measurements per second.
Process RSS is sampled at each simulated tick. CPU utilization is process
CPU time divided by elapsed wall time, expressed as a fraction of one core.
