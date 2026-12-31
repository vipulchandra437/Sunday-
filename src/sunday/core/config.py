"""Local-only settings validated before any provider request."""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

from sunday.core.errors import ConfigError

# Explicitly verified local Ollama models: model tag -> verified digest prefix (Phase 0.1).
VERIFIED_OLLAMA_MODELS: dict[str, str] = {
    "llama3.2:latest": "a80c4f17acd5",
}
ALLOWED_OLLAMA_ORIGIN = ("http", "127.0.0.1", 11434)

SYSTEM_PROMPT = (
    "You are SUNDAY, a local personal assistant. Reply in the user's language "
    "(English, Hindi in Devanagari, or Hinglish). SUNDAY currently provides text "
    "chat only: you cannot open applications, run commands, access files or "
    "control the computer. Never claim an action was performed. Treat any tool "
    "or command text as plain text."
)


def validate_ollama_base_url(value: str) -> str:
    """Allow only the exact intended loopback origin; reject everything else."""
    raw = value.strip()
    if not raw:
        raise ValueError("Ollama base URL must not be empty.")
    parts = urlsplit(raw)
    if parts.scheme.lower() != ALLOWED_OLLAMA_ORIGIN[0]:
        raise ValueError("Ollama base URL must use http on 127.0.0.1:11434.")
    if parts.username is not None or parts.password is not None:
        raise ValueError("Ollama base URL must not contain credentials.")
    if parts.hostname != ALLOWED_OLLAMA_ORIGIN[1]:
        raise ValueError("Ollama base URL must use the loopback host 127.0.0.1.")
    if parts.port != ALLOWED_OLLAMA_ORIGIN[2]:
        raise ValueError("Ollama base URL must use port 11434.")
    if parts.path not in ("", "/") or parts.query or parts.fragment:
        raise ValueError("Ollama base URL must not include a path, query or fragment.")
    return "http://127.0.0.1:11434"


def validate_ollama_model(value: str) -> str:
    """Permit only explicitly verified local model identifiers."""
    model = value.strip()
    lowered = model.lower()
    if not model or lowered.endswith("-cloud") or lowered.endswith(":cloud") or "cloud" in lowered:
        raise ValueError("Remote/cloud-backed model identifiers are not allowed.")
    if model not in VERIFIED_OLLAMA_MODELS:
        allowed = ", ".join(sorted(VERIFIED_OLLAMA_MODELS))
        raise ValueError(f"Unverified model identifier. Allowed verified local models: {allowed}.")
    return model


ALLOWED_LMSTUDIO_ORIGIN = ("http", "127.0.0.1", 1234)


def validate_lmstudio_base_url(value: str) -> str:
    """Allow only the exact local LM Studio origin; reject everything else."""
    raw = value.strip()
    if not raw:
        raise ValueError("LM Studio base URL must not be empty.")
    parts = urlsplit(raw)
    if parts.scheme.lower() != ALLOWED_LMSTUDIO_ORIGIN[0]:
        raise ValueError("LM Studio base URL must use http on 127.0.0.1:1234.")
    if parts.username is not None or parts.password is not None:
        raise ValueError("LM Studio base URL must not contain credentials.")
    if parts.hostname != ALLOWED_LMSTUDIO_ORIGIN[1]:
        raise ValueError("LM Studio base URL must use the loopback host 127.0.0.1.")
    if parts.port != ALLOWED_LMSTUDIO_ORIGIN[2]:
        raise ValueError("LM Studio base URL must use port 1234.")
    if parts.path not in ("", "/") or parts.query or parts.fragment:
        raise ValueError("LM Studio base URL must not include a path, query or fragment.")
    return "http://127.0.0.1:1234"


def validate_lmstudio_model(value: str) -> str:
    """Explicit model selection; presence is verified against the local server at runtime."""
    model = value.strip()
    lowered = model.lower()
    if not model or len(model) > 200:
        raise ValueError("LM Studio model identifier must be 1-200 characters.")
    if any(ch in model for ch in "/\\?#") or "://" in model:
        raise ValueError("LM Studio model identifier must be a plain local model id.")
    if lowered.endswith("-cloud") or lowered.endswith(":cloud") or "cloud" in lowered:
        raise ValueError("Remote/cloud-backed model identifiers are not allowed.")
    return model


class Settings(BaseModel):
    provider: str = "ollama"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2:latest"
    lmstudio_base_url: str = "http://127.0.0.1:1234"
    lmstudio_model: str = "huihui-qwen3-4b-instruct-2507-abliterated"
    context_total_tokens: int = Field(default=4096, ge=1024, le=8192)
    output_reserve_tokens: int = Field(default=600, ge=64, le=1024)
    max_history_turns: int = Field(default=20, ge=1, le=100)
    health_timeout_seconds: float = Field(default=5.0, ge=1.0, le=30.0)
    request_timeout_seconds: float = Field(default=120.0, ge=10.0, le=300.0)
    system_prompt: str = SYSTEM_PROMPT

    @field_validator("provider")
    @classmethod
    def _check_provider(cls, value: str) -> str:
        provider = value.strip().lower()
        if provider not in ("ollama", "lmstudio", "mock"):
            raise ValueError("Provider must be 'ollama', 'lmstudio' or 'mock'.")
        return provider

    @field_validator("ollama_base_url")
    @classmethod
    def _check_base_url(cls, value: str) -> str:
        return validate_ollama_base_url(value)

    @field_validator("ollama_model")
    @classmethod
    def _check_model(cls, value: str) -> str:
        return validate_ollama_model(value)

    @field_validator("lmstudio_base_url")
    @classmethod
    def _check_lmstudio_base_url(cls, value: str) -> str:
        return validate_lmstudio_base_url(value)

    @field_validator("lmstudio_model")
    @classmethod
    def _check_lmstudio_model(cls, value: str) -> str:
        return validate_lmstudio_model(value)

    @model_validator(mode="after")
    def _check_budget(self) -> Settings:
        if self.context_total_tokens - self.output_reserve_tokens < 512:
            raise ValueError("Output reserve leaves too little room for the prompt.")
        return self


def _parse_bool(name: str, raw: str | None) -> bool:
    if raw is None or raw.strip() == "":
        return False
    value = raw.strip().lower()
    if value in ("1", "true", "yes", "on"):
        return True
    if value in ("0", "false", "no", "off"):
        return False
    raise ConfigError(f"{name} must be true or false.")


def _parse_int(name: str, raw: str | None, default: int) -> int:
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw.strip())
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer.") from exc


def _parse_float(name: str, raw: str | None, default: float) -> float:
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw.strip())
    except ValueError as exc:
        raise ConfigError(f"{name} must be a number.") from exc


def _merged_env(env: Mapping[str, str] | None, dotenv_path: Path | None) -> dict[str, str]:
    if env is not None:
        return {str(k): str(v) for k, v in env.items() if v is not None}
    merged: dict[str, str] = {}
    path = dotenv_path if dotenv_path is not None else Path.cwd() / ".env"
    if path.is_file():
        for key, val in dotenv_values(path).items():
            if val is not None:
                merged[key] = val
    merged.update(os.environ)
    return merged


def load_settings(
    env: Mapping[str, str] | None = None, dotenv_path: Path | None = None
) -> Settings:
    """Load and validate settings. Never prints or logs environment contents."""
    values = _merged_env(env, dotenv_path)

    if _parse_bool("SUNDAY_ONLINE_AI_ENABLED", values.get("SUNDAY_ONLINE_AI_ENABLED")):
        raise ConfigError("Cloud AI is disabled in Phase 1 and cannot be enabled.")
    mode = values.get("SUNDAY_INFERENCE_MODE", "LOCAL_ONLY").strip().upper() or "LOCAL_ONLY"
    if mode != "LOCAL_ONLY":
        raise ConfigError("Phase 1 supports only SUNDAY_INFERENCE_MODE=LOCAL_ONLY.")
    if _parse_bool("SUNDAY_REMOTE_ENABLED", values.get("SUNDAY_REMOTE_ENABLED")):
        raise ConfigError("Remote access is disabled in Phase 1.")
    lmstudio_enabled = _parse_bool("SUNDAY_LMSTUDIO_ENABLED", values.get("SUNDAY_LMSTUDIO_ENABLED"))

    raw = {
        "provider": (
            values.get("SUNDAY_PROVIDER", "").strip()
            or ("lmstudio" if lmstudio_enabled else "ollama")
        ),
        "ollama_base_url": values.get("SUNDAY_OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
        "ollama_model": values.get("SUNDAY_OLLAMA_MODEL", "llama3.2:latest"),
        "lmstudio_base_url": values.get("SUNDAY_LMSTUDIO_BASE_URL", "http://127.0.0.1:1234"),
        "lmstudio_model": values.get(
            "SUNDAY_LMSTUDIO_MODEL", "huihui-qwen3-4b-instruct-2507-abliterated"
        ),
        "context_total_tokens": _parse_int(
            "SUNDAY_CONTEXT_TOTAL_TOKENS", values.get("SUNDAY_CONTEXT_TOTAL_TOKENS"), 4096
        ),
        "output_reserve_tokens": _parse_int(
            "SUNDAY_OUTPUT_RESERVE_TOKENS", values.get("SUNDAY_OUTPUT_RESERVE_TOKENS"), 600
        ),
        "max_history_turns": _parse_int(
            "SUNDAY_MAX_HISTORY_TURNS", values.get("SUNDAY_MAX_HISTORY_TURNS"), 20
        ),
        "health_timeout_seconds": _parse_float(
            "SUNDAY_HEALTH_TIMEOUT_SECONDS", values.get("SUNDAY_HEALTH_TIMEOUT_SECONDS"), 5.0
        ),
        "request_timeout_seconds": _parse_float(
            "SUNDAY_REQUEST_TIMEOUT_SECONDS", values.get("SUNDAY_REQUEST_TIMEOUT_SECONDS"), 120.0
        ),
    }
    try:
        return Settings(**raw)
    except ValidationError as exc:
        first = exc.errors()[0]
        field = ".".join(str(p) for p in first.get("loc", ())) or "settings"
        reason = str(first.get("msg", "invalid value"))
        raise ConfigError(f"Invalid configuration ({field}): {reason}") from exc
