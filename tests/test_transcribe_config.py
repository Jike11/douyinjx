from src.core.config import Settings, env_bool
from src.clients.transcription_client import TranscriptionClient


def test_transcription_endpoint_building() -> None:
    settings = Settings(
        llm_key="k",
        siliconflow_base_url="https://api.example.com/",
        siliconflow_transcribe_model="demo-model",
    )
    client = TranscriptionClient(settings)
    endpoint = f"{client.settings.siliconflow_base_url.rstrip('/')}/v1/audio/transcriptions"
    assert endpoint == "https://api.example.com/v1/audio/transcriptions"


def test_model_is_configurable() -> None:
    settings = Settings(
        llm_key="k",
        siliconflow_transcribe_model="custom/model",
    )
    assert settings.siliconflow_transcribe_model == "custom/model"


def test_ssl_verification_is_enabled_by_default(monkeypatch) -> None:
    monkeypatch.delenv("VERIFY_SSL", raising=False)
    assert env_bool("VERIFY_SSL") is True


def test_ssl_verification_can_be_disabled(monkeypatch) -> None:
    monkeypatch.setenv("VERIFY_SSL", "false")
    assert env_bool("VERIFY_SSL") is False
