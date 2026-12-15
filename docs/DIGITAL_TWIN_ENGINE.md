# Digital twin engine

Asset snapshots derive state from accepted sensor events. The development API
can start, pause, resume, stop, reset or inject a synthetic scenario. A single
bounded simulator runs per process and shuts down with the service. Simulator
scenario and degradation variables are excluded from state inference.
