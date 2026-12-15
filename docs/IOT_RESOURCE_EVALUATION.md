# Resource and alert evaluation

On the Windows development host, a paced 60.001-second normal run
accepted all 2,160 scheduled samples from four simulated assets at 1 Hz
and nine sensors per asset. Throughput was 36.0 samples/s. Processing
p95 was 18.107 ms, CPU use was 32.27% of one core (19.359 CPU seconds),
peak sampled process RSS was 44,351,488 bytes, and the SQLite main file
grew by 1,236,992 bytes. No alerts fired. The local in-process test does
not establish a maximum sustainable load or a production capacity.

The accelerated runs used 40 simulated seconds, two held-out seeds,
and either one or four assets. The fixed silence threshold was eight
seconds and recovery required two advancing timestamps. Measured sample
rates are event counts divided by measured process wall time. RSS is
sampled once per simulated tick.

| Scenario | Seed | Assets | Accepted | Events/s | P95 ms | CPU % of one core | Peak RSS bytes | DB growth bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal | 127 | 1 | 360 | 77.8 | 13.369 | 46.24 | 43995136 | 208896 |
| normal | 127 | 4 | 1440 | 50.5 | 31.386 | 35.03 | 44302336 | 827392 |
| normal | 241 | 1 | 360 | 46.1 | 31.639 | 33.2 | 44306432 | 208896 |
| normal | 241 | 4 | 1440 | 68.6 | 23.556 | 45.47 | 44421120 | 827392 |
| combined | 127 | 1 | 360 | 95.3 | 12.721 | 52.93 | 44376064 | 208896 |
| combined | 127 | 4 | 1440 | 100.6 | 12.698 | 59.49 | 44445696 | 827392 |
| combined | 241 | 1 | 360 | 94.3 | 12.497 | 56.91 | 44036096 | 208896 |
| combined | 241 | 4 | 1440 | 77.7 | 16.679 | 67.55 | 44257280 | 827392 |
| communication_loss | 127 | 1 | 45 | 49.9 | 19.27 | 51.96 | 44089344 | 20480 |
| communication_loss | 127 | 4 | 180 | 68.8 | 17.19 | 67.47 | 44072960 | 102400 |
| communication_loss | 241 | 1 | 45 | 64.8 | 17.372 | 69.8 | 43712512 | 20480 |
| communication_loss | 241 | 4 | 180 | 74.9 | 16.559 | 71.55 | 43712512 | 102400 |

## Event-level results

An abnormal incident matches the first qualifying alert for that asset at
or after onset. Communication loss requires a communication alert. A
combined fault requires a measurement alert. Multiple measurement rules
during one combined incident count once. Ground truth enters only matching.

| Scenario | Detected incidents | False alerts | Detection delay after onset |
| --- | ---: | ---: | --- |
| Normal | 0 of 0 across 10 asset runs | 0 | — |
| Combined fault | 10 of 10 | 0 | 13–14 simulated seconds |
| Communication loss | 10 of 10 | 0 | 7 simulated seconds |

Precision, recall and F1 were all 1.00 in these bounded cases. The loss
delay is seven seconds after programmed onset because the last successful
sample arrived one second before onset. It is eight seconds from that
sample. These scenarios exercise frozen research rules on synthetic
inputs. They leave physical asset performance and real-world fault
detection unverified.
