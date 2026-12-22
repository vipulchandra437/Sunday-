# SUNDAY Architecture

Status: Phase 0 design, updated in Phase 0.1 (Ollama-first hybrid architecture).
No runtime code exists yet beyond package markers, Phase 0 probe scripts and the
Phase 0.1 benchmark script. Module names below are the planned homes in `src/sunday/`.

> **Phase 0.1 supersedes the provider parts of this document.** Where Phase 0 said
> "LM Studio is the brain", read: **Ollama is the primary local provider, LM Studio is an
> optional alternative, cloud AI is optional and off by default.** The sections up to §10
> are preserved as the Phase 0 record; §11 onward defines the approved Phase 0.1 architecture.

## 1. Design principles

1. **Local-first**: Ollama (`127.0.0.1:11434`) is the primary local provider; LM Studio
   (`127.0.0.1:1234`) is an optional alternative; optional cloud AI is off by default and
   only used for a request the user has allowed to leave the machine.
2. **The model proposes, SUNDAY disposes**: the LLM only produces a structured
   action plan. It never receives shell access, file handles or an executor.
3. **Independent safety**: validation and permission checks live outside the
   model and outside the tools. Every action passes through them.
4. **Allowlist, not blocklist**: a tool that is not registered cannot be planned,
   validated or executed.
5. **Verify before claiming success**: a tool result is only "done" after the
   verifier confirms the expected state.
6. **Boring, small, testable pieces**: stdlib where reasonable, Pydantic for
   boundaries, dependency-injected clock/executor for tests.
7. **Budgeted for 16 GB RAM**: one local model, small prompts, short answers,
   no resident speech model when voice is idle.

## 2. Layer map

```mermaid
flowchart TD
    U[User: text or voice] --> UI[User Interface / Voice Interface]
    UI --> R[AI Model Router]
    R --> I[Intent Recognition]
    I --> P[Task Planner]
    P --> V[Structured Action Validator]
    V --> S[Independent Permission & Safety Engine]
    S -- blocked --> L[Activity Log] --> UI
    S -- needs confirmation --> C[Confirmation Prompt in UI] --> S
    S -- approved --> E[Tool Executor]
    E --> T[Tool Registry / allowlisted adapters]
    T --> W[Windows Automation Adapters]
    T --> B[Brave Browser Automation]
    T --> M[Memory & Context]
    E --> VR[Result Verification]
    VR --> L
    VR --> UI
    E -. cancel / timeout .-> X[Task Cancellation]
```

## 3. Request lifecycle

```
User Request
  -> Intent Recognition      (fast-path rules first; LLM classifier only if needed)
  -> AI Planning             (schema-constrained JSON: list of ActionSteps)
  -> Action Validation       (Pydantic: schema, enum, argument types/limits)
  -> Safety Engine           (risk tier, block rules, confirmation, rate limits)
  -> Tool Execution          (allowlisted adapter, cancellable, timeout, logged)
  -> Result Verification     (adapter-specific check, not trusting exit codes alone)
  -> User Response           (what was done, verified result or failure reason)
```

Every step emits an activity-log event keyed by `task_id` and `step_id`.

## 4. Modules and responsibilities

### 4.1 `sunday.brain` - AI brain
| Module (planned) | Responsibility |
|------------------|----------------|
| `lmstudio_client.py` | Async `httpx` client for LM Studio `/v1/chat/completions` and `/v1/models`; streaming; timeouts; retries only for idempotent reads; no secrets in logs. |
| `prompts.py` | Versioned system prompts for intent classification, planning, summarisation; untrusted-content delimiters. |
| `intent.py` | Fast-path deterministic patterns (open X, check RAM, search Y) then LLM classification fallback. Output: `Intent`. |
| `planner.py` | Asks the model for an `ActionPlan` under a strict `json_schema`; caps steps (e.g. 1-5); rejects chat-only plans early. |
| `router.py` | `ModelRouter`: picks local model by task (chat vs classify vs embed); optional online provider only if enabled and user-approved per request; health check. |

### 4.2 `sunday.core` - runtime spine
| Module (planned) | Responsibility |
|------------------|----------------|
| `models.py` | Pydantic contracts: `Intent`, `ActionStep`, `ActionPlan`, `ConfirmationRequest`, `PermissionDecision`, `ToolResult`, `VerificationResult`, `TaskState`. |
| `validator.py` | Validates plans against JSON schema, registered tool specs and argument constraints; strips unknown fields; rejects oversized input. |
| `safety.py` | `SafetyEngine`: pure function `(ActionStep, context) -> PermissionDecision` (`allow`, `confirm`, `block`). Risk table lives in data, not in prompts. |
| `registry.py` | `ToolRegistry`: allowlisted `ToolSpec` per tool (name, args schema, risk tier, verifier, cancellable). |
| `executor.py` | `ToolExecutor`: runs one validated step with timeout, cancellation token, error mapping, logging; produces `ToolResult`. |
| `verifier.py` | Runs the tool's verifier after execution; converts result into `VerificationResult(verified: bool, evidence)`. |
| `cancel.py` | `CancellationToken` / `TaskManager`: cooperative cancellation, kill of child processes, closing browser contexts. |
| `errors.py` | Error taxonomy: `ValidationError`, `PermissionDenied`, `ConfirmationRequired`, `ToolError`, `VerificationFailed`, `Cancelled`, `Timeout`. |
| `logging.py` | `ActivityLog`: structured, redacted, rotating local log + SQLite activity table; one record per state transition. |

### 4.3 `sunday.tools` - contracts and registration
- Declarative `ToolSpec` objects (no execution code here).
- Risk tier and confirmation policy per tool, mirrored in `docs/SECURITY.md`.
- Phase 1 registers only safe read-only/system-info tools to prove the pipeline.

### 4.4 `sunday.platform_win` - Windows adapters
| Module (planned) | Responsibility | Risk |
|------------------|----------------|------|
| `system_info.py` | CPU/RAM/disk/battery/OS info via `psutil` (and WMI only where needed) | allow |
| `apps.py` | Open approved apps from a fixed executable allowlist; never arbitrary paths/args | allow |
| `files_read.py` | Read allowed text files inside user-documented roots; size cap; deny credential locations | allow |
| `files_write.py` | Move/delete/move-to-recycle-bin with confirmation (later phase) | confirm |
| `audio.py` | Volume via `pycaw` (later phase) | allow (bounded) |
| `display.py` | Brightness via `screen-brightness-control` (later phase) | allow (bounded) |
| `power.py` | Shutdown/restart/lock with confirmation (later phase) | confirm |
| `windows_ui.py` | `pywinauto` window control for approved apps only (later phase) | confirm/allow per action |

There is **no** generic shell, PowerShell, cmd, registry or elevation adapter in
any phase. If a capability needs one of those, it is built as a narrow adapter
with fixed templates and its own allowlist, or not built at all.

### 4.5 Brave browser automation (`sunday.browser`, planned under `services` or its own package)
- Playwright driving the installed Brave executable with a dedicated
  `user-data-dir` (`%LOCALAPPDATA%\SUNDAY\brave-profile`), never the personal profile.
- Capabilities (in order): open URL, public web search, read visible page text,
  extract structured search results, then later form-filling behind confirmation.
- All page text is wrapped as untrusted content before it reaches the model.
- Verification: compare final URL/title/DOM state against the requested outcome.
- One browser context per task; closed on task end, cancel or error.

### 4.6 `sunday.memory` - memory and context
- SQLite (stdlib `sqlite3`) at `%LOCALAPPDATA%\SUNDAY\data\sunday.db`.
- Planned tables: `conversations`, `messages`, `tasks`, `actions`, `confirmations`, `settings`.
- Context builder: recent turns + explicit user facts + summaries; hard token budget; never sends the whole history.
- Embedding search with the local embedding model is optional and later.

### 4.7 `sunday.voice`
- `stt.py`: faster-whisper (CTranslate2) with small model, loaded on demand, unloaded when idle.
- `tts.py`: Windows SAPI (`System.Speech` via PowerShell or `winrt`/`pyttsx3`-free approach) by default; Edge-TTS optional and only for non-sensitive text.
- `wake.py`: openWakeWord; custom "Hey Sunday" model to be prepared (see `docs/DECISIONS.md` U-005).
- `hotkey.py`: push-to-talk and emergency-stop hotkeys.

### 4.8 `sunday.ui` and `sunday.services`
- CustomTkinter dark theme: chat/transcript view, plan & permission cards
  (Allow once / Deny), activity log view, mic button, emergency stop always visible.
- System tray via pystray: show/hide, pause listening, quit.
- Startup: off by default; user toggle in settings (writes/removes user-level
  autostart entry only when the user turns it on).
- `services` also hosts the background task runner and settings store.

## 5. Key contracts (Phase 1, indicative shapes)

```json
{
  "steps": [
    {
      "tool": "get_system_info",
      "arguments": {"metric": "ram"},
      "reason": "user asked for current RAM usage"
    }
  ]
}
```

Hard rules encoded in the schema and re-checked by Pydantic/validator:
- `steps` is a list with 1..5 items; unknown keys rejected.
- `tool` must match an enum of registered tool names passed into the schema.
- `arguments` keys must match that tool's declared argument schema (flat scalar values).
- The model has no field for "confirmed": confirmations come only from the user
  through the UI/CLI and are bound to a hash of the exact step + expiry.
- A chat-only request produces `{"steps": [], "reply": "..."}` or a separate
  chat path, never a tool call.

## 6. Safety engine interaction

```
ActionStep + TaskContext
  -> validate against ToolSpec
  -> risk tier lookup (allow / confirm / block)
  -> hard block rules (credential paths, elevation, shell, mass delete, ...)
  -> confirmation gate if required (exact action hash, short expiry, single use)
  -> rate limit / loop guard (max steps per task, max actions per minute)
  -> Decision
```

The engine is deterministic and unit-testable without an LLM. See `docs/SECURITY.md`.

## 7. Result verification

| Action type | Verification strategy |
|-------------|-----------------------|
| `get_system_info` | Result is freshly sampled data from `psutil` with timestamp. |
| `open_application` | Process/window for the approved app appears after launch; otherwise fail. |
| `read_file` | File exists, inside allowed root, size/encoding as expected; return checksum/preview. |
| `web_search` | Browser navigated to expected search URL and result nodes exist; extract titles/URLs. |
| `open_url` | Page reached expected host; title captured; page error states rejected. |
| Future write/delete/move | Post-condition check (existence, recycle-bin presence, hash) before reporting success. |

If verification fails, the user sees "action executed but not verified" with the
reason. SUNDAY never reports success on an unverified action.

## 8. Error handling, cancellation, logging

- Every task has a `task_id`; every step has a `step_id`.
- Errors are typed (section 4.2) and mapped to user-facing messages in the
  user's language.
- Cancellation: UI Stop button, emergency-stop hotkey, or task timeout sets the
  token; executor aborts waits, kills child processes it started, closes browser
  contexts; state becomes `cancelled`.
- Logs: local JSON-lines or SQLite rows with timestamp, task_id, tool, redacted
  arguments, decision, duration, verification outcome, error. No full page text
  or message bodies by default; redaction list applies.
- Retries: only read-only idempotent tool calls, max 1 retry, never for writes,
  launches or confirmations.

## 9. Model router and hybrid AI (Phase 0 view - superseded by §11-§13)

- Phase 0 default: `lmstudio` provider only (`SUNDAY_LM_BASE_URL`).
- Health check on startup: `GET /v1/models`; if down, show a clear "LM Studio
  server not reachable" state and how to start it. SUNDAY does not start
  LM Studio silently in Phase 1 (decision for later; `autoStartOnLaunch=false`).
- Optional online provider: disabled unless `SUNDAY_ONLINE_AI_ENABLED=true` and
  a key is present; routing to it requires explicit user consent per request
  (or a user-enabled rule), and personal content is never sent automatically.
- Task classes: `chat`, `classify`, `plan`, `summarize`, `embed`. Fast paths can
  bypass the LLM for trivial intents to save latency and RAM.

## 10. Planned source layout (grows per phase, no placeholder modules)

```
src/sunday/
├── __init__.py
├── core/          models, validator, safety, registry, executor, verifier, cancel, errors, logging, router
├── brain/         lmstudio_client, prompts, intent, planner
├── tools/         ToolSpec definitions
├── platform_win/  adapters
├── voice/         stt, tts, wake, hotkey
├── memory/        store, context
├── ui/            app, theme, tray
├── services/      settings, startup, task runner, browser (or sunday.browser)
└── assets/        icons, sounds (added when real assets exist)
```

Phase 0 intentionally created only `__init__.py` markers; every other module
arrives with its tests in the phase that needs it. Phase 0.1 adds no modules.

## 11. Phase 0.1 - Ollama-first hybrid architecture (M3)

### 11.1 Four logical components (one application, simple modules)

No microservices, containers, brokers or distributed infrastructure. These are
Python packages / responsibilities inside one process (plus the optional future
web process for P10).

| Component | Responsibility | Package(s) |
|---|---|---|
| **SUNDAY Desktop** | Windows chat UI, voice input/output, settings, task activity, approval dialogs, emergency stop | `sunday.ui`, `sunday.voice` |
| **SUNDAY Brain** | Provider adapters, provider router, intent recognition, task planning, structured output, context management | `sunday.brain`, `sunday.memory` |
| **SUNDAY Agent** | Tool registry, independent safety engine, Windows automation, Brave automation, scoped filesystem access, task execution, result verification, audit | `sunday.core`, `sunday.tools`, `sunday.platform_win`, `sunday.browser` (planned) |
| **SUNDAY Cloud** | Optional cloud intelligence, future secure remote connectivity, device authentication, task delivery, mobile dashboard, remote device status | `sunday.brain.providers.cloud` (future), `sunday.services.remote` (future), `sunday.services.dashboard` (future) |

SUNDAY Cloud is **logical**: in P1-P8 it is only an outbound HTTPS client for optional cloud
inference. Remote connectivity (P9) and dashboard (P10) are future phases and disabled by default.

### 11.2 Provider abstraction

```
                 +--------------------- SUNDAY Brain ---------------------+
User request --> | ProviderRouter -> AIProvider (one of below)             |
                 |   OllamaProvider | LMStudioProvider | OptionalCloudProvider | MockProvider |
                 +--------------------------------------------------------+
                                        |
                       text / structured data only (never tool execution)
                                        v
                 Validator -> SafetyEngine -> Executor -> Verifier
```

Common interface (all providers expose the same capabilities):

| Capability | Contract |
|---|---|
| Health check | `health_check() -> HealthStatus(ok, latency_ms, detail)`; short timeout (e.g. 2 s) |
| Model discovery | `list_models() -> list[ModelInfo(id, local: bool, context_max, capabilities)]` |
| Text generation | `generate(GenerationRequest) -> GenerationResult` |
| Structured generation | `generate_structured(request, json_schema) -> StructuredResult` |
| Streaming | `stream(request) -> AsyncIterator[StreamChunk]` where supported |
| Timeout handling | Every call takes `timeout_s`; timeout -> typed `ProviderTimeout` |
| Cancellation | Every call takes a `CancellationToken`; best-effort abort of HTTP stream/request |
| Capability reporting | `capabilities(model) -> ProviderCapabilities(streaming, json_schema, native_tools, languages, context_max, is_local)` |

`GenerationRequest`: `task_class` (`chat|classify|plan|summarize|embed`), `messages`, `max_tokens`,
`temperature`, optional `response_schema`, optional `tools`, `timeout_s`, `cancel_token`,
`privacy` (`local_only` | `cloud_allowed`).
`GenerationResult`: `text`, optional `parsed` (validated JSON), optional `tool_calls`, `usage`
(prompt/completion tokens), `latency_s`, `ttft_s`, `provider`, `model`, `finish_reason`.
Errors: `ProviderUnavailable`, `ProviderTimeout`, `ProviderCancelled`, `ProviderBadRequest`,
`ProviderProtocolError`, `ProviderRateLimited`, `ProviderAuthError`.

**No provider receives a tool executor, filesystem handle, process handle or shell.** Providers
only turn messages into text/JSON/tool-call suggestions; those suggestions are untrusted input
to the validator. No provider can bypass the safety engine.

#### Provider-specific facts and limitations (verified or documented)

| Provider | Endpoint / API | Structured output | Tools | Streaming | Known limitations |
|---|---|---|---|---|---|
| **OllamaProvider** (primary local) | `http://127.0.0.1:11434` native API (`/api/chat`, `/api/tags`, `/api/ps`, `/api/version`) | `format=<JSON schema>` (grammar-constrained) | Native `tools` supported, but benchmark shows weak discipline on `llama3.2` (B04/B07/B10 failed) -> prefer schema-constrained JSON plans, validate everything | NDJSON stream (`stream: true`) | CPU-only on this laptop (integrated GPU dropped unless `OLLAMA_IGPU_ENABLE=1`); keep-alive default ~5 min (set explicitly); reject model names ending `-cloud` / cloud-backed models (Ollama app has cloud integration enabled); no auth (localhost only) |
| **LMStudioProvider** (optional local) | `http://127.0.0.1:1234/v1` OpenAI-compatible | `response_format.type=json_schema` strict works; `json_object` is rejected (HTTP 400) | Native tool calling worked in probes; still validated externally | SSE | JIT model loading; context x parallel slots drives RAM (32768 x 4 slots = 8.5 GB measured); do not keep loaded alongside Ollama's model; `logSensitiveData=true` currently set in LM Studio |
| **OptionalCloudProvider** (optional) | HTTPS OpenAI-compatible endpoint (Gemini / Groq candidates; pricing & quotas UNKNOWN) | Depends on provider; schema validated locally regardless | Not used for approval/decisions | SSE where supported | Disabled by default; per-request consent; redaction; no paid fallback; logs prompts on provider side under its policy |
| **MockProvider** (tests) | In-process, no network | Returns canned text/JSON/tool calls from a script | Canned | Optional | Test-only; deterministic; used to test safety/validator without a model |

### 11.3 Operating modes

| Mode | Reasoning provider | Execution | Status |
|---|---|---|---|
| `LOCAL_ONLY` (default) | Ollama; LM Studio only as optional local fallback if user enabled it (one model loaded at a time) | Local agent | Default for all development and normal use |
| `CLOUD_ONLY` | Configured cloud provider (`SUNDAY_ONLINE_AI_ENABLED=true` + key) | Local agent (permitted actions only) | Optional, user-enabled; no cloud configured -> clear error, no paid fallback |
| `HYBRID` | Router chooses local vs cloud per policy: task class, privacy tag, availability, resource state | Local agent | Optional, user-enabled policy |
| `REMOTE` | Not an inference provider; an access channel. Remote tasks may use any explicitly permitted inference mode | Local agent with remote-task lifecycle (see `docs/REMOTE_ACCESS.md`) | Disabled by default; future phase P9; unavailable in Phase 0.1/P1 |

Router rules:
1. Deterministic fast paths run first and never call a provider.
2. `privacy=local_only` can never be routed to cloud, even in HYBRID.
3. No silent fallback from local to cloud: switching to cloud requires enabled mode + consent policy + UI indication.
4. Local fallback order in `LOCAL_ONLY`: Ollama -> LM Studio (only if enabled and RAM allows, and Ollama's model is unloaded first).
5. If the selected provider is unavailable, return a typed error with actionable status ("Ollama not reachable at 127.0.0.1:11434 - start Ollama"); never invent an answer.
6. One local generation at a time (single-flight queue); bounded queue.
7. In CLOUD_ONLY/HYBRID with cloud selected, optionally unload the local model if no local task is running, then **verify** memory was released (`/api/ps`, `lms ps`, free RAM) before reporting it.

### 11.4 Deterministic fast path

Bounded, unambiguous commands are recognized by static patterns (English, Hindi, Hinglish)
without any model call, and produce the **same `ActionStep`/`ActionPlan` schema** as
model-generated plans. They then go through the exact same validator, safety engine,
confirmation rules, executor, verifier and audit log.

| Example utterance | Fast-path action | Tier |
|---|---|---|
| "Open Calculator" / "calculator kholo" | `open_application(name="calculator")` | allow |
| "Open Brave" | `open_application(name="brave")` | allow |
| "Check battery" / "battery kitni hai" | `get_system_info(metric="battery")` | allow |
| "Check RAM" / "RAM usage check karo" | `get_system_info(metric="ram")` | allow |
| "Set volume to 40" / "volume 40 karo" | `set_volume(level=40)` | allow (0-100 integer only) |
| "Check CPU" / "disk space" | `get_system_info(metric="cpu"|"disk")` | allow |

Rules: single explicit intent only; numeric values parsed deterministically and range-checked
(out-of-range is rejected with a message, never clamped); multi-intent or ambiguous text goes to
the planner; destructive/sensitive commands never have fast paths (they go through planning +
confirmation); the fast-path table is a static allowlist with unit tests proving it cannot skip
the safety engine.

### 11.5 Execution boundary (same for all inputs)

```
User request (local UI, voice or authenticated remote)
  -> Intent recognition (fast path first, else AI planner via any provider)
  -> Strict schema validation (Pydantic; unknown tool/arg -> reject)
  -> Independent SafetyEngine (tier, block rules, confirmation binding, limits)
  -> Trusted approval when required (local UI; sensitive remote actions local-only)
  -> Allowlisted executor (timeout, cancellation)
  -> Result verification
  -> Redacted audit event
  -> User response
```

### 11.6 Planned package additions (Phase 1+, none created in Phase 0.1)

```
src/sunday/brain/providers/__init__.py   provider protocol, request/result models, errors
src/sunday/brain/providers/ollama.py     OllamaProvider
src/sunday/brain/providers/lmstudio.py   LMStudioProvider
src/sunday/brain/providers/cloud.py      OptionalCloudProvider (P7)
src/sunday/brain/providers/mock.py       MockProvider
src/sunday/brain/router.py               provider router + modes + single-flight queue
src/sunday/brain/fastpath.py             deterministic fast-path table
```

## 12. Phase 0.1 - Resource and context optimization (M4)

Target machine: 16 GB RAM laptop (15.34 GB usable), integrated GPU, measured free RAM
1.6-1.9 GB with LM Studio 32768-context model + Brave + OpenCode (Phase 0), 4.4-5.0 GB
during controlled single-model benchmarks at ctx 4096 (Phase 0.1).

### 12.1 Prompt length vs runtime context capacity
- **Prompt length** = tokens SUNDAY actually sends (system + history + user text + untrusted
  content + output reserve). Controlled by SUNDAY's context builder.
- **Runtime context capacity** = KV cache the server allocates. Ollama: `options.num_ctx`
  (requested per call, e.g. 4096). LM Studio: `-c` at load time x `--parallel` slots
  (e.g. `-c 4096 --parallel 1`). This allocation costs RAM even when prompts are short:
  LM Studio at 32768 x 4 slots used 8.5 GB; at 4096 x 1 slot 4.4 GB; Ollama `llama3.2` at
  ctx 4096 3.1 GB (measured).
- Rule: SUNDAY sends `num_ctx=4096` to Ollama per request and expects LM Studio to be loaded
  at ctx <= 8192 with `--parallel 1`. `prompt_tokens + max_tokens <= runtime_context`.
  If a prompt would exceed the budget, trim history/untrusted content first; never silently
  raise context or switch providers.

### 12.2 Initial settings (proposed; all bounded)
| Setting | Initial value | Notes |
|---|---|---|
| Context budget | 4096 tokens total per call | Expand to 8192 only if benchmarks justify and RAM >= 3 GB free |
| Budget split | system <= 400, history <= 1200, untrusted content <= 1500, output reserve <= 600 | Enforced by context builder |
| Max output tokens | chat <= 300, classify/plan <= 200, summary <= 200 | Shorter = faster on this hardware |
| Planner steps | 1-5 per task | Reject more |
| Task queue | depth 2, 1 executing | Bounded |
| Local generations in flight | 1 | Single-flight lock in router |
| Streaming | On for chat | First token shown immediately |
| System prompts | Short, versioned, < 400 tokens | No few-shot bloat |
| Voice (STT/TTS) | Lazy load on first use; unload after idle (proposal: 5 min) | Not resident at idle |
| Browser automation | Lazy launch per task; close on task end/cancel/error | Dedicated profile |
| Embedding model | Not loaded; optional later, on demand only | Saves ~0.1-0.3 GB (estimate, measure in P7) |
| Simultaneous heavy models | Forbidden | Ollama model unloaded before LM Studio fallback; verified via `/api/ps` and `lms ps` |
| Keep-alive | Ollama explicit short TTL (proposal: 5 min default, 0 when switching/cloud) | Release RAM when idle |

### 12.3 Design targets (goals, NOT measured results)
| Metric | Target | Basis |
|---|---|---|
| Idle app memory (UI + tray, no model/voice/browser) | <= 250 MB | Design goal; measure in P5 |
| Typical local text task, system-wide peak (app + Ollama llama3.2 @4096) | <= 4.5 GB | Measured provider peak 3.1 GB + app target 0.25 GB + headroom |
| LM Studio fallback task, system-wide peak (Qwen3-4B @4096, 1 slot) | <= 5.5 GB | Measured provider peak 4.36 GB + headroom |
| UI interaction feedback | <= 100 ms | Design goal; no model call on UI thread |
| Warm first-token latency (Ollama llama3.2, ctx 4096) | <= 1.0 s median | Measured median 0.159 s; cold load adds ~8-9 s |
| Short chat reply (<= 60 tokens, warm) | <= 10 s | Measured ~8 tok/s decode + prompt processing |
| Structured plan (<= 200 tokens, warm) | <= 30 s | Measured B05/B08 wall times |
| Fast-path task execution (no LLM) | <= 1.5 s | Design goal; measure in P3 |
| Background CPU (idle, no voice wake) | <= 2% average | Design goal; measure in P8 |
| Low-memory warning threshold | free RAM < 1.5 GB | Configurable; warning suggests closing apps or cloud/smaller task |

### 12.4 Resource monitoring (future, P8)
`psutil` sampler every 5-10 s (low overhead), exposed to the UI status panel. Before loading
LM Studio fallback or a voice model, check free RAM and the other provider's loaded state;
refuse with a clear message rather than thrash. When switching to cloud inference, optionally
unload the local model only when no local task is running, then verify via `/api/ps`,
`lms ps` and system free RAM that memory was actually released; if not verified, report it.

### 12.5 Measurement separation
Historical Phase 0 numbers (LM Studio at ctx 32768 under memory pressure) and Phase 0.1
numbers (single model, ctx 4096) are stored in separate files and never mixed in reports:
`docs/phase0_lm_probe_results.json`, `docs/phase0_behaviour_probe.json` (historical) vs
`docs/phase0_1_*_bench.json` and `docs/MODEL_BENCHMARK.md` (new).

## 13. Phase 2 - Agent intelligence and safety engine (implemented, simulated)

The execution boundary in section 1 is now implemented for the chat/agent preview path,
with every tool simulated. Full design: `docs/AGENT_ENGINE.md`; tool catalog:
`docs/TOOL_REGISTRY.md`.

```
User request -> intent (deterministic EN/HI/Hinglish fast path or structured planner)
-> strict schema validation (Pydantic v2, bounded, unknown fields rejected)
-> semantic validation against the explicit request
-> independent SafetyEngine (ALLOW / CONFIRM / BLOCK, whole-plan scan)
-> trusted approval (single-use, 120 s, bound to task+action+canonical args hash)
-> simulated allowlisted executor (isolated in-memory environment)
-> independent verification (re-reads environment, ignores executor message)
-> redacted bounded activity record -> truthful response
```

New layers (all under `src/sunday/`): `core/{schemas,intent,registry,planner,
semantic_validator,policy,approval,executor,verification,task_manager}.py`,
`tools/{base,mock_apps,mock_system,mock_browser,mock_files,mock_notes}.py`,
`services/audit.py`, `ui/{task_card,approval_dialog,activity_panel}.py`.

Key invariants:

- Model output is never an authority: IDs, permissions, approvals and execution are
  trusted-code decisions. Model-supplied `approved`/`trusted`/`elevated` fields are rejected.
- BLOCK cannot be confirmed; one blocked step rejects the whole plan before simulation.
- Fast paths emit the same `ActionPlan` and pass the same validator, semantic check,
  policy, approval and simulation pipeline.
- The task state machine is whitelisted; one active task plus a bounded queue.
- All simulated tools operate only on in-memory synthetic state; no OS handle, real
  process, real file, real browser or network request exists in this layer.

Not in Phase 2: real Windows/Brave adapters, input automation, shell, elevation, cloud,
remote access, voice, persistent memory. Phase 3 extension points are described in
`docs/AGENT_ENGINE.md` section 12.

## 14. Phase 2.1 - intelligence and reliability optimization (implemented, simulated)

Phase 2.1 keeps the Phase 2 execution boundary unchanged (all 25 tools simulated) and
optimizes the deterministic and planner layers around it:

- **Intent (`core/intent.py`):** Devanagari-aware token boundaries, `brave browser` alias,
  expanded status-query coverage, explanatory/how-to/educational guards, path-aware
  filesystem category selection, ambiguous-object clarification with path guard, and
  overflow clarification for more than five deterministic commands (no silent truncation).
- **Semantic validation (`core/semantic_validator.py`):** independent deterministic checks
  with explicit outcomes, required destructive tools, explicit negation/restriction checks,
  CHAT/action rejection and dynamic value comparison. The validator never corrects a plan.
- **Planner (`core/planner.py`):** tighter schema instructions, failure classification,
  context-budget-enforced message assembly with minimal history, one bounded repair, and
  fail-closed behavior when the budget cannot be met.
- **Orchestration (`core/task_manager.py`):** approval id storage and atomic consumption
  immediately before simulated CONFIRM steps, `ApprovalError` -> `BLOCKED` with no side
  effects, bounded clarification follow-up context (120 s TTL, cleared on unrelated input).
- **Evaluation (`scripts/phase2_1_live_evaluation.py`, `docs/phase2_1_eval_dataset.json`):**
  frozen 121-case synthetic dataset (61 development, 60 held-out, includes the historical 25
  cases) with independent scoring of routing, planner exact-plan, semantic validation,
  safety, execution/verification and model calls; `full`, `planner-only` and `end-to-end`
  modes; sanitized checkpoint/resume; baseline comparison rescoring the historical records
  independently (a blocked wrong plan is planner FAIL and safety PASS).
- **Performance evidence:** `scripts/phase2_1_performance_probe.py` records deterministic
  intent latency, simulated execution latency, UI feedback latency, idle app memory and
  per-route model-call counts without any live model call.

No real adapters, cloud, remote, voice, persistence or shell exist in this layer. Live
evaluation results are recorded in `docs/PHASE_2_1_EVALUATION.md`.
