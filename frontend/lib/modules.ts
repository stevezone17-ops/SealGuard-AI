export const dashboardModules = [
  { id: "visual-inspection", name: "Visual Inspection", description: "Localize visible seal anomalies from calibrated images and present evidence for review.", prerequisite: "A labeled O-ring dataset with specimens and lots held out of training." },
  { id: "condition-monitoring", name: "Condition Monitoring", description: "Review hydraulic subsystem condition from synchronized measurements.", prerequisite: "A validated ingestion contract and a held-out hydraulic fault benchmark." },
  { id: "predictive-maintenance", name: "Predictive Maintenance", description: "Evaluate maintenance recommendations supported by longitudinal observations.", prerequisite: "Relevant longitudinal records and an agreed definition of end of life." },
  { id: "digital-twin", name: "Digital Twin", description: "Compare simulated hydraulic scenarios under documented assumptions.", prerequisite: "A verified simulation model and explicit provenance labels." },
  { id: "explainable-ai", name: "Explainable AI", description: "Trace model outputs to image regions or signals that a reviewer can inspect.", prerequisite: "Validated baseline models and explanation fidelity checks." },
  { id: "model-performance", name: "Model Performance", description: "Review held-out benchmark metrics.", prerequisite: "A local evaluated model registry." },
  { id: "reports", name: "Reports", description: "Compile inspection or monitoring evidence for engineering review.", prerequisite: "Versioned inspection records and a reporting contract." },
  { id: "system-settings", name: "System Settings", description: "Provide operator controls for validated runtime settings.", prerequisite: "Authenticated operator roles and a configuration audit trail." },
] as const;
