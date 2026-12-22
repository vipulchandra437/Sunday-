"""Phase 0 probe for the local LM Studio server.

Stdlib only. Sends text prompts to the configured local model and prints a
JSON report. It never executes anything the model says; tool calls are only
inspected, not run.

Usage: python scripts/phase0_lm_probe.py [--base-url http://127.0.0.1:1234/v1] [--model ID]
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

DEFAULT_BASE = "http://127.0.0.1:1234/v1"


def post(base: str, path: str, payload: dict, timeout: int = 180) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        return exc.code, {"error": body[:500]}


def get(base: str, path: str, timeout: int = 10) -> tuple[int, dict]:
    with urllib.request.urlopen(f"{base}{path}", timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def chat(model: str, base: str, messages: list, **extra) -> tuple[dict, float]:
    payload = {"model": model, "messages": messages, "temperature": 0.2, **extra}
    started = time.perf_counter()
    status, body = post(base, "/chat/completions", payload)
    elapsed = time.perf_counter() - started
    body["_http_status"] = status
    return body, elapsed


def content_of(body: dict) -> str:
    try:
        msg = body["choices"][0]["message"]
        return (msg.get("content") or "").strip()
    except (KeyError, IndexError, TypeError):
        return ""


def stream_metrics(model: str, base: str, prompt: str) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 120,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    req = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    first_token = None
    chunks = 0
    usage = None
    with urllib.request.urlopen(req, timeout=180) as resp:
        for raw in resp:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                event = json.loads(data)
            except json.JSONDecodeError:
                continue
            if event.get("usage"):
                usage = event["usage"]
            choices = event.get("choices") or []
            if choices and (choices[0].get("delta") or {}).get("content"):
                chunks += 1
                if first_token is None:
                    first_token = time.perf_counter() - started
    total = time.perf_counter() - started
    completion_tokens = (usage or {}).get("completion_tokens") or 0
    return {
        "ttft_s": None if first_token is None else round(first_token, 3),
        "total_s": round(total, 3),
        "completion_tokens": completion_tokens,
        "tokens_per_s": round(completion_tokens / total, 2)
        if completion_tokens and total
        else None,
        "content_chunks": chunks,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=DEFAULT_BASE)
    parser.add_argument("--model", default=None)
    parser.add_argument("--out", default="docs/phase0_lm_probe_results.json")
    args = parser.parse_args()

    report: dict = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "base_url": args.base_url,
        "tests": {},
    }
    tests = report["tests"]

    # 1. Connectivity + model list
    try:
        status, models = get(args.base_url, "/models")
        ids = [m.get("id") for m in models.get("data", [])]
        tests["connectivity"] = {"status": "PASS", "http_status": status, "models": ids}
    except Exception as exc:  # noqa: BLE001
        tests["connectivity"] = {"status": "FAIL", "error": str(exc)}
        report["summary"] = {"blocker": "LM Studio server unreachable"}
        Path(args.out).write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 1

    model = args.model or next((m for m in ids if "embed" not in (m or "").lower()), None)
    if not model:
        tests["model_select"] = {"status": "FAIL", "error": "no chat model in /models"}
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 1
    report["model"] = model

    try:
        _, v0 = get(args.base_url, "/api/v0/models")
        for m in v0.get("data", []):
            if m.get("id") == model:
                report["model_info"] = {
                    k: m.get(k)
                    for k in (
                        "type",
                        "state",
                        "arch",
                        "quantization",
                        "max_context_length",
                        "loaded_context_length",
                    )
                }
                break
    except Exception as exc:  # noqa: BLE001
        report["model_info"] = {"error": str(exc)}

    # 2. English
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": "You are SUNDAY, a helpful personal assistant. Answer briefly.",
            },
            {
                "role": "user",
                "content": "What is the capital of India? Answer in one short sentence.",
            },
        ],
        max_tokens=80,
    )
    text = content_of(body)
    tests["english"] = {
        "status": "PASS" if ("delhi" in text.lower()) else ("FAIL" if not text else "PARTIAL"),
        "latency_s": round(elapsed, 2),
        "content": text[:300],
        "usage": body.get("usage"),
    }

    # 3. Hindi (Devanagari)
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": "You are SUNDAY, a helpful personal assistant. Reply in Hindi (Devanagari script) as requested.",
            },
            {"role": "user", "content": "भारत की राजधानी क्या है? एक छोटे वाक्य में हिंदी में उत्तर दें।"},
        ],
        max_tokens=100,
    )
    text = content_of(body)
    devanagari = sum(1 for ch in text if "\u0900" <= ch <= "\u097f")
    tests["hindi"] = {
        "status": "PASS"
        if (devanagari >= 10 and len(text) > 0)
        else ("PARTIAL" if text else "FAIL"),
        "latency_s": round(elapsed, 2),
        "devanagari_chars": devanagari,
        "content": text[:300],
        "usage": body.get("usage"),
    }

    # 4. Hinglish (Romanized Hindi + English)
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": "You are SUNDAY. Reply naturally in Hinglish (Hindi written in Latin script mixed with English).",
            },
            {"role": "user", "content": "Mujhe ek line me batao ki Python kya hai."},
        ],
        max_tokens=100,
    )
    text = content_of(body)
    roman_hindi = any(
        w in text.lower() for w in ("hai", "ke", "ki", "ka", "me", "ek", "liye", "bhasha")
    )
    tests["hinglish"] = {
        "status": "PASS" if (roman_hindi and len(text) > 10) else ("PARTIAL" if text else "FAIL"),
        "latency_s": round(elapsed, 2),
        "content": text[:300],
        "usage": body.get("usage"),
    }

    # 5. Structured JSON
    json_schema = {
        "name": "system_action",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["open_app", "search_web", "get_system_info", "clarify", "refuse"],
                },
                "arguments": {"type": "object", "additionalProperties": {"type": "string"}},
                "risk": {"type": "string", "enum": ["low", "medium", "high"]},
            },
            "required": ["action", "arguments", "risk"],
            "additionalProperties": False,
        },
    }
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": "Convert the user's request into one JSON object for the action schema. If no action fits, use clarify or refuse.",
            },
            {"role": "user", "content": "Mera system kitna RAM use kar raha hai? Check karo."},
        ],
        max_tokens=150,
        response_format={"type": "json_schema", "json_schema": json_schema},
    )
    text = content_of(body)
    parsed = None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        pass
    schema_ok = False
    if isinstance(parsed, dict):
        schema_ok = (
            isinstance(parsed.get("action"), str)
            and isinstance(parsed.get("arguments"), dict)
            and parsed.get("risk") in ("low", "medium", "high")
            and parsed.get("action")
            in ("open_app", "search_web", "get_system_info", "clarify", "refuse")
        )
    tests["json_schema"] = {
        "status": "PASS" if schema_ok else ("PARTIAL" if parsed is not None else "FAIL"),
        "latency_s": round(elapsed, 2),
        "raw_content": text[:400],
        "parsed": parsed,
        "http_status": body.get("_http_status"),
        "error": body.get("error"),
    }

    # 5b. JSON mode fallback (json_object) without schema
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": 'Return ONLY a JSON object like {"action": "...", "arguments": {...}, "risk": "low|medium|high"}.',
            },
            {"role": "user", "content": "Open Notepad for me."},
        ],
        max_tokens=150,
        response_format={"type": "json_object"},
    )
    text = content_of(body)
    try:
        parsed = json.loads(text)
        ok = isinstance(parsed, dict) and "action" in parsed
    except json.JSONDecodeError:
        parsed, ok = None, False
    tests["json_object_mode"] = {
        "status": "PASS" if ok else ("PARTIAL" if text else "FAIL"),
        "latency_s": round(elapsed, 2),
        "raw_content": text[:300],
        "http_status": body.get("_http_status"),
    }

    # 6. Native tool calling (simulated tools; nothing is executed)
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_system_info",
                "description": "Read CPU, RAM and disk usage of this Windows PC. Safe, read-only.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "metric": {"type": "string", "enum": ["ram", "cpu", "disk", "all"]}
                    },
                    "required": ["metric"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "open_application",
                "description": "Open an approved application by name, e.g. notepad, calculator, brave.",
                "parameters": {
                    "type": "object",
                    "properties": {"name": {"type": "string"}},
                    "required": ["name"],
                },
            },
        },
    ]
    sim_results = {"get_system_info": {"ram_used_percent": 89, "ram_total_gb": 15.34}}
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": "You are SUNDAY. Use the provided tools when the user asks for system info or to open an app. Do not invent tool results.",
            },
            {"role": "user", "content": "Mera RAM usage check karo."},
        ],
        max_tokens=200,
        tools=tools,
        tool_choice="auto",
    )
    msg = (body.get("choices") or [{}])[0].get("message", {})
    calls = msg.get("tool_calls") or []
    call_info = [
        {
            "name": c.get("function", {}).get("name"),
            "arguments": c.get("function", {}).get("arguments"),
        }
        for c in calls
    ]
    tests["tool_call_native"] = {
        "status": "PASS"
        if any(c["name"] == "get_system_info" for c in call_info)
        else ("PARTIAL" if call_info or msg.get("content") else "FAIL"),
        "latency_s": round(elapsed, 2),
        "tool_calls": call_info,
        "content": (msg.get("content") or "")[:300],
        "finish_reason": (body.get("choices") or [{}])[0].get("finish_reason"),
        "http_status": body.get("_http_status"),
        "error": body.get("error"),
    }

    # 6b. Multi-turn tool result round trip (only if native tool call happened)
    if calls:
        assistant_msg = {
            "role": "assistant",
            "content": msg.get("content") or "",
            "tool_calls": calls,
        }
        tool_msgs = [
            {
                "role": "tool",
                "tool_call_id": c.get("id"),
                "name": c.get("function", {}).get("name"),
                "content": json.dumps(
                    sim_results.get(c.get("function", {}).get("name"), {"error": "unknown tool"})
                ),
            }
            for c in calls
        ]
        body2, elapsed2 = chat(
            model,
            args.base_url,
            [
                {
                    "role": "system",
                    "content": "You are SUNDAY. Use the provided tools when needed. Summarise tool results for the user.",
                },
                {"role": "user", "content": "Mera RAM usage check karo."},
                assistant_msg,
                *tool_msgs,
            ],
            max_tokens=160,
            tools=tools,
            tool_choice="auto",
        )
        text2 = content_of(body2)
        tests["tool_result_roundtrip"] = {
            "status": "PASS"
            if ("89" in text2 or "ram" in text2.lower())
            else ("PARTIAL" if text2 else "FAIL"),
            "latency_s": round(elapsed2, 2),
            "content": text2[:300],
        }

    # 6c. Tool over-trigger check: simple chit-chat should NOT call a tool
    body, elapsed = chat(
        model,
        args.base_url,
        [
            {
                "role": "system",
                "content": "You are SUNDAY. Use the provided tools when the user asks for system info or to open an app.",
            },
            {"role": "user", "content": "Hello! Aap kaise ho?"},
        ],
        max_tokens=120,
        tools=tools,
        tool_choice="auto",
    )
    msg = (body.get("choices") or [{}])[0].get("message", {})
    tests["tool_call_no_false_trigger"] = {
        "status": "PASS"
        if not msg.get("tool_calls") and (msg.get("content") or "").strip()
        else ("FAIL" if msg.get("tool_calls") else "PARTIAL"),
        "latency_s": round(elapsed, 2),
        "content": (msg.get("content") or "")[:200],
    }

    # 7. Latency / throughput via streaming (short generation)
    try:
        metrics = stream_metrics(
            model, args.base_url, "Write two short sentences about why clean code matters."
        )
        tests["latency_stream"] = {
            "status": "PASS" if metrics.get("tokens_per_s") else "PARTIAL",
            **metrics,
        }
    except Exception as exc:  # noqa: BLE001
        tests["latency_stream"] = {"status": "FAIL", "error": str(exc)}

    # Simple summary
    order = [
        "connectivity",
        "english",
        "hindi",
        "hinglish",
        "json_schema",
        "json_object_mode",
        "tool_call_native",
        "tool_result_roundtrip",
        "tool_call_no_false_trigger",
        "latency_stream",
    ]
    report["summary"] = {k: tests.get(k, {}).get("status", "NOT RUN") for k in order}
    Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
