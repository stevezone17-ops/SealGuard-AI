"""A bounded, seeded hydraulic telemetry generator."""

import math
import random
from datetime import datetime, timedelta
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.telemetry import SENSORS, Telemetry


class Scenario(StrEnum):
    NORMAL = "normal"
    LEAKAGE = "leakage"
    PRESSURE = "pressure"
    HEAT = "overheating"
    VIBRATION = "vibration"
    PUMP = "pump_degradation"
    SENSOR = "sensor_malfunction"
    LINK = "communication_loss"
    COMBINED = "combined"


class SimulationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)
    sample_hz: float = Field(default=1, ge=0.1, le=20)
    seconds: int = Field(default=120, ge=1, le=3600)
    assets: int = Field(default=1, ge=1, le=16)
    noise: float = Field(default=1, ge=0, le=3)
    scenario: Scenario = Scenario.NORMAL
    severity: float = Field(default=0.7, ge=0, le=1)
    onset: float = Field(default=10, ge=0, le=3600)
    recovery: float | None = Field(default=None, ge=0, le=3600)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)


class Simulator:
    def __init__(self, config: SimulationConfig, run_id: str, start: datetime):
        self.config = config
        self.run_id = run_id
        self.start = start
        self.reset()

    def reset(self):
        self.tick = 0
        self.state = "stopped"
        self.scenario = self.config.scenario
        self.onset = self.config.onset
        self.random = [random.Random(self.config.seed + i) for i in range(self.config.assets)]

    def transition(self, action: str):
        states = {
            ("stopped", "start"): "running",
            ("running", "pause"): "paused",
            ("paused", "resume"): "running",
            ("running", "stop"): "finished",
            ("paused", "stop"): "finished",
        }
        if (self.state, action) not in states:
            raise ValueError("Invalid simulator transition")
        self.state = states[self.state, action]

    def inject(self, scenario: Scenario):
        if self.state not in {"running", "paused"}:
            raise ValueError("Start the simulation before injecting a fault")
        self.scenario = scenario
        self.onset = self.tick / self.config.sample_hz

    def step(self) -> list[Telemetry]:
        if self.state != "running":
            return []
        elapsed = self.tick / self.config.sample_hz
        if elapsed >= self.config.seconds:
            self.state = "finished"
            return []
        sequence = self.tick
        self.tick += 1
        cfg = self.config
        active = elapsed >= self.onset and (cfg.recovery is None or elapsed < cfg.recovery)
        fault = self.scenario if active and cfg.severity > 0 else Scenario.NORMAL
        severity = cfg.severity * min(1, max(0, elapsed - self.onset) / 20)
        records = []
        for i, rng in enumerate(self.random):
            pressure = 120 + rng.gauss(0, 1.5 * cfg.noise)
            flow = 25 + rng.gauss(0, 0.3 * cfg.noise)
            temperature = 48 + rng.gauss(0, 0.25 * cfg.noise)
            vibration = 1.5 + rng.gauss(0, 0.08 * cfg.noise)
            leakage = 0.02
            if fault in {Scenario.LEAKAGE, Scenario.COMBINED}:
                leakage += severity * 0.6
                pressure -= severity * 35
                flow -= severity * 7
            if fault in {Scenario.PRESSURE, Scenario.COMBINED}:
                pressure += cfg.severity * 45 * math.sin(elapsed)
            if fault in {Scenario.HEAT, Scenario.COMBINED}:
                temperature += severity * 34
            if fault in {Scenario.VIBRATION, Scenario.PUMP, Scenario.COMBINED}:
                vibration += severity * 5
            if fault == Scenario.PUMP:
                flow -= severity * 9
            power = pressure * 100_000 * flow / 60_000 / 0.8
            values = (
                pressure,
                temperature,
                23.0,
                flow,
                1500.0,
                power / 400,
                vibration,
                power,
                leakage,
            )
            if fault == Scenario.LINK:
                continue
            for (sensor, (_, unit)), value in zip(SENSORS.items(), values, strict=True):
                missing = fault == Scenario.SENSOR and sensor == "pressure" and sequence % 2 == 0
                records.append(
                    Telemetry(
                        version=1,
                        run_id=self.run_id,
                        asset_id=f"hydraulic-{i + 1:03d}",
                        sensor_id=sensor,
                        unit=unit,
                        value=None if missing else value,
                        event_time=self.start + timedelta(seconds=elapsed),
                        sequence=sequence,
                        sample_hz=cfg.sample_hz,
                        provenance="synthetic",
                        quality="missing" if missing else "observed",
                    )
                )
        return records
