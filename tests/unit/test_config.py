from __future__ import annotations

import pytest

from sunday.core.config import VERIFIED_OLLAMA_MODELS, load_settings
from sunday.core.errors import ConfigError


def test_defaults_are_local_only_and_cpu_intent() -> None:
    settings = load_settings({})
    assert settings.provider == "ollama"
    assert settings.ollama_base_url == "http://127.0.0.1:11434"
    assert settings.ollama_model == "llama3.2:latest"
    assert settings.context_total_tokens == 4096
    assert settings.output_reserve_tokens == 600
    assert settings.max_history_turns == 20
    assert "text chat only" in settings.system_prompt
    assert "llama3.2:latest" in VERIFIED_OLLAMA_MODELS


def test_trailing_slash_on_exact_origin_is_normalised() -> None:
    settings = load_settings({"SUNDAY_OLLAMA_BASE_URL": "http://127.0.0.1:11434/"})
    assert settings.ollama_base_url == "http://127.0.0.1:11434"


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://localhost:11434",
        "http://0.0.0.0:11434",
        "http://192.168.1.10:11434",
        "http://[::1]:11434",
        "http://127.0.0.1:11435",
        "http://127.0.0.1",
        "https://127.0.0.1:11434",
        "http://user:pass@127.0.0.1:11434",
        "http://127.0.0.1:11434@evil.example",
        "http://127.0.0.1:11434/api",
        "http://127.0.0.1:11434?x=1",
        "http://127.0.0.1:11434#frag",
        "http://127.0.0.1:11434.evil.example",
        "",
    ],
)
def test_alternate_or_unsafe_origins_rejected(bad_url: str) -> None:
    with pytest.raises(ConfigError):
        load_settings({"SUNDAY_OLLAMA_BASE_URL": bad_url})


@pytest.mark.parametrize(
    "bad_model",
    [
        "llama3.2:latest-cloud",
        "gemma4:31b-cloud",
        "llama3.2:cloud",
        "cloud-model",
        "llama3.2:3b",
        "llama3.2",
        "unknown:latest",
        "",
    ],
)
def test_unverified_and_remote_backed_models_rejected(bad_model: str) -> None:
    with pytest.raises(ConfigError):
        load_settings({"SUNDAY_OLLAMA_MODEL": bad_model})


@pytest.mark.parametrize(
    "env",
    [
        {"SUNDAY_ONLINE_AI_ENABLED": "true"},
        {"SUNDAY_INFERENCE_MODE": "CLOUD_ONLY"},
        {"SUNDAY_INFERENCE_MODE": "HYBRID"},
        {"SUNDAY_REMOTE_ENABLED": "true"},
        {"SUNDAY_PROVIDER": "cloud"},
    ],
)
def test_disabled_modes_and_unknown_provider_rejected(env: dict[str, str]) -> None:
    with pytest.raises(ConfigError):
        load_settings(env)


def test_lmstudio_provider_is_optional_and_never_the_default() -> None:
    assert load_settings({}).provider == "ollama"
    assert load_settings({"SUNDAY_LMSTUDIO_ENABLED": "true"}).provider == "lmstudio"
    assert load_settings({"SUNDAY_PROVIDER": "lmstudio"}).provider == "lmstudio"
    assert (
        load_settings({"SUNDAY_PROVIDER": "ollama", "SUNDAY_LMSTUDIO_ENABLED": "true"}).provider
        == "ollama"
    )


def test_lmstudio_origin_is_loopback_only() -> None:
    for bad in (
        "http://192.168.1.5:1234",
        "http://127.0.0.1:11434",
        "https://127.0.0.1:1234",
        "http://localhost:1234",
        "http://127.0.0.1:1234/v1",
    ):
        with pytest.raises(ConfigError):
            load_settings({"SUNDAY_LMSTUDIO_BASE_URL": bad})


def test_mock_provider_must_be_explicit() -> None:
    settings = load_settings({"SUNDAY_PROVIDER": "mock"})
    assert settings.provider == "mock"


@pytest.mark.parametrize(
    "env",
    [
        {"SUNDAY_CONTEXT_TOTAL_TOKENS": "abc"},
        {"SUNDAY_OUTPUT_RESERVE_TOKENS": "10"},
        {"SUNDAY_CONTEXT_TOTAL_TOKENS": "1024", "SUNDAY_OUTPUT_RESERVE_TOKENS": "600"},
        {"SUNDAY_HEALTH_TIMEOUT_SECONDS": "0"},
        {"SUNDAY_REQUEST_TIMEOUT_SECONDS": "9999"},
        {"SUNDAY_ONLINE_AI_ENABLED": "maybe"},
    ],
)
def test_invalid_numeric_or_boolean_settings_rejected(env: dict[str, str]) -> None:
    with pytest.raises(ConfigError):
        load_settings(env)
