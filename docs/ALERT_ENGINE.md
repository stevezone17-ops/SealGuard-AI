# Alert engine

Three consecutive fresh, in-order observations outside an engineering band
create a research alert. Missing observations interrupt the measurement streak.
An active alert suppresses repeated
notifications for the same sensor and asset. A healthy observation resolves
it. Operators may acknowledge alerts in the development environment.

The service checks previously observed assets every 250 ms. A communication
warning opens after SEALGUARD_IOT_SILENCE_SECONDS without fresh telemetry
(default 8). This signals loss of visibility into the asset. The equipment's
physical operating state remains unknown. Older buffered samples cannot
clear the warning. SEALGUARD_IOT_RECOVERY_SAMPLES distinct advancing
timestamps (default 2) resolve it. Acknowledgment survives resolution.
