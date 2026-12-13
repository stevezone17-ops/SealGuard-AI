# API usage

With the local API running, invoke GET on http://127.0.0.1:8000/health or http://127.0.0.1:8000/api/v1/status. The interactive contract is at http://127.0.0.1:8000/docs.

The live development liveness response was `{"status":"ok"}`. The live status response reported `api_version` as `1.0.0`, `environment` as `development`, and a module list beginning with `{"id":"system-api","name":"System API","state":"implemented"}`.

Every routed response carries `X-Request-ID`. Errors include `code`, `message` and `request_id`. Unknown routes return 404 with code `http_404`. Exception details are kept out of client responses.

`GET /api/v1/datasets/status` returns each registered dataset's version,
acquisition, validation, processing, available record count, readiness
and known limitation. Missing or invalid manifests yield unavailable
status and a null record count. Set `SEALGUARD_DATA_ROOT` when serving
manifests from a custom directory.

## Benchmark predictions

Browse `GET /api/v1/models`, `GET /api/v1/models/status` and
`GET /api/v1/models/{model_id}` for local registry metadata. The inventory
includes held-out confusion matrices where available.

Use `POST /api/v1/predictions/ai4i` and `POST /api/v1/predictions/anomaly`
with product type and the documented temperature (K), rotational speed
(rpm), torque (Nm) and tool wear (min) fields. The anomaly endpoint uses
the AI4I detector and reports a statistical novelty score.

Use `GET /api/v1/models/hydraulic/samples` for allowed validation cycle IDs
and `POST /api/v1/predictions/hydraulic` with `model` and `cycle_id`.
Cooler and accumulator evaluation results are visible in model
performance. Prediction for those targets is unavailable.
