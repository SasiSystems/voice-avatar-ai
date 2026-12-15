import pytest
from _pytest.monkeypatch import MonkeyPatch
from core.settings import Settings


def test_settings_load_environment_and_mask_secret(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_API_BASE_URL", "https://example.invalid/v1")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv("LLM_API_KEY", "test-secret")
    monkeypatch.setenv("ALLOWED_ORIGINS", '["http://localhost:3000"]')

    settings = Settings.from_environment()

    assert str(settings.llm_api_base_url) == "https://example.invalid/v1"
    assert settings.llm_model == "test-model"
    assert settings.llm_api_key.get_secret_value() == "test-secret"
    assert "test-secret" not in repr(settings)


def test_settings_reject_invalid_origin_json(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("ALLOWED_ORIGINS", "not-json")

    with pytest.raises(ValueError, match="ALLOWED_ORIGINS"):
        Settings.from_environment()


def test_settings_reject_nonpositive_audio_limit(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("MAX_AUDIO_BYTES", "0")

    with pytest.raises(ValueError, match="Invalid service configuration"):
        Settings.from_environment()