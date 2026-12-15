"""Versioned contract for research telemetry."""

from datetime import UTC, datetime
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

SENSORS = {
    "pressure": ("valve", "bar"),
    "fluid_temperature": ("cooler", "degC"),
    "ambient_temperature": ("facility", "degC"),
    "flow": ("pump", "L/min"),
    "speed": ("pump", "rpm"),
    "current": ("pump", "A"),
    "vibration": ("pump", "mm/s"),
    "power": ("pump", "W"),
    "leakage_proxy": ("seal", "index"),
}
ASSET_PATTERN = r"^hydraulic-[0-9]{3}$"
IDENTIFIER_PATTERN = r"^[a-zA-Z0-9_-]{1,64}$"


class Telemetry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)

    version: Literal[1]
    asset_id: Annotated[str, Field(pattern=ASSET_PATTERN)]
    run_id: Annotated[str, Field(pattern=IDENTIFIER_PATTERN)]
    sensor_id: str
    unit: str
    event_time: AwareDatetime
    sequence: Annotated[int, Field(strict=True, ge=0, le=2**63 - 1)]
    sample_hz: Annotated[float, Field(strict=True, gt=0, le=100)]
    provenance: Literal["synthetic", "uci_hydraulic_replay"]
    quality: Literal["observed", "missing"]
    value: Annotated[float, Field(strict=True)] | None

    @field_validator("event_time")
    @classmethod
    def utc_event_time(cls, value: datetime) -> datetime:
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def check_measurement(self):
        expected = SENSORS.get(self.sensor_id)
        if expected is None or self.unit != expected[1]:
            raise ValueError("Unknown sensor or incompatible unit")
        if (self.value is None) != (self.quality == "missing"):
            raise ValueError("Missing measurements must have a null value")
        if self.provenance == "uci_hydraulic_replay" and self.sensor_id not in {
            "pressure",
            "power",
            "flow",
            "fluid_temperature",
            "vibration",
        }:
            raise ValueError("Sensor is not available for hydraulic benchmark replay")
        return self


class ReceivedTelemetry(BaseModel):
    model_config = ConfigDict(frozen=True)

    event: Telemetry
    ingested_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
