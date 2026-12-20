# SUNDAY Architecture

Status: Phase 0 design. No runtime code exists yet beyond package markers and
Phase 0 probe scripts. Module names below are the planned homes in `src/sunday/`.

## 1. Design principles

1. **Local-first**: LM Studio on `127.0.0.1:1234` is the default brain. Online AI
   is optional, off by default, and only used for a request the user has allowed
   to leave the machine.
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

## 9. Model router and hybrid AI

- Default: `lmstudio` provider only (`SUNDAY_LM_BASE_URL`).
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
arrives with its tests in the phase that needs it.
