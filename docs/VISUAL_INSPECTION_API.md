# Visual inspection API

GET /api/v1/vision/status reports benchmark domain and availability. GET /api/v1/vision/models lists local evaluated model identifiers. GET /api/v1/vision/models/{identifier} returns the evaluation card. POST /api/v1/vision/inspect?model={identifier} accepts raw JPEG, PNG or WebP bytes. The decoder verifies actual format and loads pixels. The default body limit is 5 MiB (SEALGUARD_VISION_MAX_BYTES), with a four-million-pixel cap and one concurrent inspection per process. Inputs are kept in memory. Oversize, invalid-image, busy and unavailable responses use 413, 415, 429 and 503 respectively.

Success returns inspection ID, model hash and ID, source dimensions, decision, threshold, score, latency, limitations and estimated regions. Spatial models also return PNG mask and heatmap data URLs. The dashboard supports file selection, drag-and-drop, preview, model selection, upload progress and overlay opacity.
