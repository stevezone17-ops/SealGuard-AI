from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SEALGUARD_", env_file=".env", extra="ignore")

    environment: Literal["development", "test", "production"] = "development"
    data_root: Path = Path(__file__).resolve().parents[3] / "data"
    mqtt_enabled: bool = False
    database_url: SecretStr | None = None
    metrics_token: SecretStr | None = None
    embedded_job_worker: bool = True
    iot_workspace_id: UUID | None = None
    iot_allowed_assets: list[str] = []
    iot_silence_seconds: float = Field(default=8, ge=1, le=600)
    iot_recovery_samples: int = Field(default=2, ge=1, le=20)
    iot_alert_cooldown_seconds: int = Field(default=10, ge=0, le=300)
    iot_retention_days: int = Field(default=7, ge=1, le=90)
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    @field_validator("metrics_token")
    @classmethod
    def validate_metrics_token(cls, value):
        if value is not None and len(value.get_secret_value()) < 32:
            raise ValueError("Metrics token requires at least 32 characters")
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, origins: list[str]) -> list[str]:
        for origin in origins:
            url = urlsplit(origin)
            if (
                url.scheme not in {"http", "https"}
                or not url.hostname
                or url.username is not None
                or url.path
                or url.query
                or url.fragment
                or any(character.isspace() for character in origin)
                or origin != f"{url.scheme}://{url.netloc}"
            ):
                raise ValueError("CORS origins must be explicit HTTP(S) origins")
            _ = url.port
        return origins
