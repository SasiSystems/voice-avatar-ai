import json
import os
from typing import Any

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, SecretStr, ValidationError


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    llm_api_base_url: AnyHttpUrl | None = None
    llm_model: str = ""
    llm_api_key: SecretStr = SecretStr("")
    allowed_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"],
        min_length=1,
    )
    max_audio_bytes: int = Field(default=10_485_760, gt=0)
    max_turn_seconds: int = Field(default=30, gt=0)
    max_session_seconds: int = Field(default=600, gt=0)
    max_concurrent_sessions: int = Field(default=50, gt=0)
    requests_per_ip_per_minute: int = Field(default=10, gt=0)

    @classmethod
    def from_environment(cls) -> "Settings":
        raw: dict[str, Any] = {}
        env_names = {
            "llm_api_base_url": "LLM_API_BASE_URL",
            "llm_model": "LLM_MODEL",
            "llm_api_key": "LLM_API_KEY",
            "max_audio_bytes": "MAX_AUDIO_BYTES",
            "max_turn_seconds": "MAX_TURN_SECONDS",
            "max_session_seconds": "MAX_SESSION_SECONDS",
            "max_concurrent_sessions": "MAX_CONCURRENT_SESSIONS",
            "requests_per_ip_per_minute": "REQUESTS_PER_IP_PER_MINUTE",
        }
        for field, env_name in env_names.items():
            if env_name in os.environ:
                raw[field] = os.environ[env_name]

        if "ALLOWED_ORIGINS" in os.environ:
            try:
                raw["allowed_origins"] = json.loads(os.environ["ALLOWED_ORIGINS"])
            except json.JSONDecodeError as exc:
                raise ValueError("ALLOWED_ORIGINS must be a JSON array of origins") from exc

        try:
            return cls.model_validate(raw)
        except ValidationError as exc:
            raise ValueError("Invalid service configuration") from exc