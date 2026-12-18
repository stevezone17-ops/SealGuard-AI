"""Transparent research priority, separate from physical safety risk."""

from app.services.twin import LIMITS


def prioritize(alert):
    evidence = alert["evidence"]
    rule = alert["rule"]
    value = evidence.get("value")
    bounds = LIMITS.get(rule)
    category = "low"
    reasons = ["An existing recorded alert requires review"]
    if alert["state"] == "resolved":
        category = "informational"
        reasons = ["Recorded alert has recovered or was resolved"]
    elif rule == "communication_loss":
        category = "medium"
        reasons = ["Telemetry silence prevents interpreting equipment condition"]
    elif value is not None and bounds:
        deviation = max(bounds[0] - value, value - bounds[1], 0) / (bounds[1] - bounds[0])
        category = "critical" if deviation >= 1 else "high" if deviation >= 0.5 else "medium"
        reasons = [f"Deviation is {deviation:.3f} times the research reference-band width"]
    recorded = evidence.get("priority")
    levels = {"informational": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
    if alert["state"] != "resolved" and recorded in levels and levels[recorded] > levels[category]:
        category = recorded
        reasons.append("Persisted lifecycle escalation; inspect priority history")
    return {
        "priority": category,
        "rule_version": "priority-v1",
        "reasons": reasons,
        "thresholds": bounds,
        "evidence": evidence,
        "evidence_quality": "recorded alert evidence; completeness not calibrated",
        "limitations": [
            "Research operational priority, not certified safety risk",
            "Unknown asset criticality is not invented",
            "No failure probability or physical diagnosis",
        ],
    }
