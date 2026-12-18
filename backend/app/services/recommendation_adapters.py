"""Pure evidence adapter validation. No scores are combined into a probability."""

from datetime import timedelta


def adapt(sources, now):
    if not sources:
        return {"status": "abstained", "reason": "No supporting evidence"}
    assets = {str(source["asset_id"]) for source in sources if source.get("asset_id")}
    if len(assets) != 1 or any(not source.get("asset_id") for source in sources):
        return {"status": "abstained", "reason": "A common recorded asset association is required"}
    reasons = []
    limitations = []
    support = []
    conflicting = []
    for source in sources:
        if not now - timedelta(hours=1) <= source["created_at"] <= now:
            return {
                "status": "abstained",
                "reason": "Evidence is stale or future-dated; regenerate or review separately",
            }
        result = source["result"]
        kind = source["kind"]
        if kind == "model":
            explanation = source.get("explanation", {})
            if (
                result.get("model_id") not in {"ai4i", "hydraulic-valve", "hydraulic-pump-leakage"}
                or result.get("predicted_class") is None
                or explanation.get("status") != "supported"
                or not explanation.get("records")
            ):
                return {
                    "status": "abstained",
                    "reason": "Supported stored AI4I prediction and matching explanation required",
                }
            if result.get("version") != explanation.get("model_version"):
                return {
                    "status": "abstained",
                    "reason": "Prediction/explanation model version mismatch",
                }
            if not result.get("input_values"):
                return {"status": "abstained", "reason": "Original feature contract unavailable"}
            reasons.append(
                "Review prediction and signed attributions; physical causes remain unconfirmed"
            )
            if (
                result["model_id"] in {"ai4i", "hydraulic-pump-leakage"}
                and result["predicted_class"] == 0
            ) or (result["model_id"] == "hydraulic-valve" and result["predicted_class"] == 100):
                conflicting.append("Model did not predict an elevated class")
        elif kind == "visual":
            if (
                not result.get("explanation_metadata")
                or result.get("score") is None
                or result.get("threshold") is None
            ):
                return {
                    "status": "abstained",
                    "reason": "Frozen visual threshold and explanation provenance required",
                }
            reasons.append(
                "Qualified review of anomaly score, threshold and available image artifacts"
            )
            if result["score"] <= result["threshold"]:
                conflicting.append("Visual model did not exceed its frozen image threshold")
            limitations.append(
                "No defect category inferred; missing historical images cannot be recreated"
            )
        elif kind == "diagnostic":
            reasons.append("Review recorded diagnostic observations and missing evidence")
            if result.get("missing") or result.get("stale"):
                conflicting.append("Diagnostic evidence incomplete or stale at observation")
        support.append(
            {
                "kind": kind,
                "id": str(source["id"]),
                "timestamp": source["created_at"].isoformat(),
                "result": result,
                "explanation": source.get("explanation"),
            }
        )
        limitations.extend(
            result.get("limitations", [])
            if isinstance(result.get("limitations"), list)
            else [str(result.get("limitation", "Research benchmark"))]
        )
    return {
        "status": "supported",
        "rule_version": "recommendation-adapters-v1",
        "human_approval_required": True,
        "physical_action_automatic": False,
        "suggestion": "; ".join(reasons),
        "supporting_evidence": support,
        "conflicting_evidence": conflicting,
        "missing_evidence": ["Current physical inspection and manufacturer operating context"],
        "alternatives": [
            "Sensor or acquisition error",
            "Changed operating conditions",
            "Benchmark domain mismatch",
        ],
        "priority": "low" if conflicting else "medium",
        "limitations": limitations
        + ["Independent evidence sources are not combined into a failure probability"],
    }
