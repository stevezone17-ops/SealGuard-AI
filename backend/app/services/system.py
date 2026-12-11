from app.core.config import Settings
from app.schemas.system import Module, SystemStatus

API_VERSION = "1.0.0"


def describe_system(settings: Settings) -> SystemStatus:
    planned = (
        ("visual-inspection", "Visual Inspection"),
        ("condition-monitoring", "Condition Monitoring"),
        ("predictive-maintenance", "Predictive Maintenance"),
        ("digital-twin", "Digital Twin"),
        ("explainable-ai", "Explainable AI"),
        ("reports", "Reports"),
    )
    return SystemStatus(
        api_version=API_VERSION,
        environment=settings.environment,
        modules=[
            Module(id="system-api", name="System API", state="implemented"),
            *(Module(id=key, name=name, state="planned") for key, name in planned),
        ],
    )
