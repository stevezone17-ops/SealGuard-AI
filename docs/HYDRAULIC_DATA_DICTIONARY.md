# UCI hydraulic condition monitoring

The [UCI release](https://doi.org/10.24432/C5CW21) by Helwig, Pignanelli and
Schütze is licensed CC BY 4.0. Its 60-second cycles are aligned by publisher
row number. The loader uses one-based cycle identifiers and retains native rates.

| Channels | Quantity | Unit | Hz | Samples per cycle |
| --- | --- | --- | ---: | ---: |
| PS1–PS6 | Pressure | bar | 100 | 6000 |
| EPS1 | Motor power | W | 100 | 6000 |
| FS1–FS2 | Volume flow | L/min | 10 | 600 |
| TS1–TS4 | Temperature | °C | 1 | 60 |
| VS1 | Vibration velocity | mm/s | 1 | 60 |
| CE | Virtual cooling efficiency | % | 1 | 60 |
| CP | Virtual cooling power | kW | 1 | 60 |
| SE | Efficiency factor | % | 1 | 60 |

Profile columns in order are cooler efficiency (3, 20, 100%), valve condition
(73, 80, 90, 100%), internal pump leakage (0 none, 1 weak, 2 severe),
accumulator pressure (90, 100, 115, 130 bar), and stability (0 stable,
1 static conditions may still be pending). Cooler and valve values decrease
with severity. The experiment covers one rig and has no seal life labels.

Run `python -m ml.datasets.hydraulic` to download and inspect the release.
The local manifest records observed shapes, missing values, profile counts
and hashes. SHA-256 records the bytes received from UCI over HTTPS.

## Local acquisition evidence

Verified 2205 cycles across 17 channels.
The observed matrices match the per-channel sample counts above. No sensor
values were missing. Stable cycles numbered 1449 and
cycles flagged potentially unstable numbered 756.

Archive size was 76601704 bytes.
Archive SHA-256 was $(@{records=2205; dimensions=; missing=; label_counts=; id=hydraulic; version=uci-447; source=https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems; download=https://archive.ics.uci.edu/static/public/447/condition%2Bmonitoring%2Bof%2Bhydraulic%2Bsystems.zip; license=CC BY 4.0; acquisition=acquired; validation=pending; processing=pending; sha256=24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2; files=}.sha256).
