"""Phase 1 opt-in live smoke test (real Ollama, synthetic prompts only).

Run ONLY when no other heavy local model is resident, e.g. after pausing
OpenCode and unloading LM Studio's model. This script never unloads, loads or
reconfigures any inference service; it refuses to run if it detects another
loaded local model.

    .\\.venv\\Scripts\\python.exe scripts\\phase1_live_smoke.py
    .\\.venv\\Scripts\\python.exe scripts\\phase1_live_smoke.py --out docs\\phase1_live_smoke.json
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from pathlib import Path
from typing import Any

import httpx
import psutil

from sunday.brain.context import build_context
from sunday.brain.providers.base import CancelToken, ChatRequest
from sunday.brain.providers.ollama import OllamaProvider
from sunday.core.config import load_settings
from sunday.core.errors import ConfigError, ProviderError, SundayError

LMSTUDIO_MODELS_URL = "http://127.0.0.1:1234/api/v0/models"
LOW_MEMORY_THRESHOLD_GB = 1.5
PROMPTS: tuple[tuple[str, str], ...] = (
    ("en", "Explain binary search in 3 short sentences."),
    ("hi", "बाइनरी सर्च को 3 छोटे वाक्यों में समझाइए।"),
    ("hinglish", "Binary search ko 3 short sentences mein simple Hinglish mein samjhao."),
)


def lmstudio_loaded_models() -> list[str]:
    """Read-only check for a resident LM Studio model. Failure means unknown/not running."""
    try:
        with httpx.Client(trust_env=False, follow_redirects=False, timeout=1.5) as client:
            response = client.get(LMSTUDIO_MODELS_URL)
            if response.status_code != 200:
                return []
            payload = response.json()
    except (httpx.HTTPError, ValueError):
        return []
    entries = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(entries, list):
        return []
    loaded: list[str] = []
    for entry in entries:
        if isinstance(entry, dict) and entry.get("state") == "loaded":
            model_id = entry.get("id")
            if isinstance(model_id, str) and model_id:
                loaded.append(model_id)
    return loaded


def provider_process_mb() -> float:
    """Sum working sets of local inference processes (ollama, llama-server, LM Studio)."""
    total = 0
    for proc in psutil.process_iter(["name"]):
        try:
            name = (proc.info.get("name") or "").lower()
            if name.startswith(("ollama", "llama-server", "lm studio", "lmstudio")):
                total += proc.memory_info().rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return round(total / (1024 * 1024), 1)


class Sampler(threading.Thread):
    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.stop_event = threading.Event()
        self.samples: list[tuple[float, float]] = []

    def run(self) -> None:
        while not self.stop_event.is_set():
            free_gb = psutil.virtual_memory().available / (1024**3)
            self.samples.append((provider_process_mb(), free_gb))
            self.stop_event.wait(0.25)

    def summary(self) -> dict[str, Any]:
        if not self.samples:
            return {}
        return {
            "samples": len(self.samples),
            "peak_provider_process_mb": round(max(s[0] for s in self.samples), 1),
            "min_system_free_gb": round(min(s[1] for s in self.samples), 2),
            "low_memory_warning_threshold_gb": LOW_MEMORY_THRESHOLD_GB,
            "low_memory_warning_triggered": min(s[1] for s in self.samples)
            < LOW_MEMORY_THRESHOLD_GB,
        }


def run_smoke(settings: Any) -> dict[str, Any]:
    provider = OllamaProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        health_timeout=settings.health_timeout_seconds,
        request_timeout=settings.request_timeout_seconds,
    )
    try:
        lm_loaded = lmstudio_loaded_models()
        if lm_loaded:
            raise ProviderError(
                "Refusing live run: LM Studio has a loaded model ("
                + ", ".join(lm_loaded)
                + "). Unload it first; only one heavy local model at a time."
            )
        status = provider.check_status()
        if status.state.value not in ("unloaded", "ready"):
            raise ProviderError(f"Refusing live run: {status.state.value}: {status.detail}")
        models = provider.list_local_models()
        others = [m.id for m in models if m.loaded and m.id != provider.model]
        if others:
            raise ProviderError(
                "Refusing live run: another Ollama model is loaded (" + ", ".join(others) + ")."
            )
        was_loaded = any(m.id == provider.model and m.loaded for m in models)
        free_before_gb = round(psutil.virtual_memory().available / (1024**3), 2)

        sampler = Sampler()
        sampler.start()
        results: list[dict[str, Any]] = []
        try:
            for index, (lang, prompt) in enumerate(PROMPTS):
                messages = build_context(
                    settings.system_prompt,
                    [],
                    prompt,
                    context_total_tokens=settings.context_total_tokens,
                    output_reserve_tokens=settings.output_reserve_tokens,
                )
                request = ChatRequest(
                    request_id=f"phase1-live-{lang}",
                    messages=messages,
                    num_ctx=settings.context_total_tokens,
                    max_tokens=settings.output_reserve_tokens,
                )
                started = time.perf_counter()
                first_token: float | None = None
                parts: list[str] = []
                for chunk in provider.stream_chat(request, CancelToken()):
                    if first_token is None:
                        first_token = time.perf_counter() - started
                    parts.append(chunk)
                total = time.perf_counter() - started
                text = "".join(parts)
                results.append(
                    {
                        "lang": lang,
                        "phase": "cold" if (index == 0 and not was_loaded) else "warm",
                        "ok": bool(text.strip()),
                        "ttft_s": round(first_token, 3) if first_token is not None else None,
                        "total_s": round(total, 3),
                        "chars": len(text),
                    }
                )
        finally:
            sampler.stop_event.set()
            sampler.join(timeout=1.0)

        memory = sampler.summary()
        memory["free_ram_before_gb"] = free_before_gb
        return {
            "provider": provider.name,
            "model": provider.model,
            "model_was_loaded_before": was_loaded,
            "results": results,
            "memory": memory,
            "all_ok": all(item["ok"] for item in results),
            "note": "Synthetic prompts only; client-side measurements; no unload/load performed.",
        }
    finally:
        provider.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Phase 1 opt-in live Ollama smoke test")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()
    try:
        settings = load_settings()
        if settings.provider != "ollama":
            raise ConfigError("Live smoke test requires SUNDAY_PROVIDER=ollama.")
        report = run_smoke(settings)
    except (ConfigError, SundayError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.out is not None:
        args.out.write_text(text + "\n", encoding="utf-8")
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
