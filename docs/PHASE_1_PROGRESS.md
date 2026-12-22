# SUNDAY — Phase 1 Progress Checkpoint

Authoritative checkpoint for **Phase 1 — Local model integration and minimal desktop chat**.
Status values: `PENDING` | `IN_PROGRESS` | `PASS` | `FAIL` | `BLOCKED` | `NOT_RUN` | `CONDITIONAL`.

## Current state

| Field | Value |
|---|---|
| Phase | Phase 1 |
| Current milestone | M0-M6 complete; live smoke later run by the user (PASS) |
| Final Phase 1 status | **PASS** (2026-12-21) - offline/unit/security checks, manual GUI launch and the user-run live Ollama smoke (EN/HI/Hinglish) passed; LM Studio adapter explicitly deferred |
| Last updated | 2026-12-21 |

## Milestone board

| Milestone | Description | Status |
|---|---|---|
| M0 | Baseline | PASS |
| M1 | Isolated build and launch | PASS |
| M2 | Provider boundary and model readiness | PASS (offline/mock + live via phase1 smoke) |
| M3 | Streaming and session control | PASS (offline/mock + live via phase1 smoke) |
| M4 | Minimal CustomTkinter desktop | PASS (mock + read-only live health check) |
| M5 | Verify and measure | PASS (offline/mock + manual GUI + user-run live Ollama smoke) |
| M6 | Handoff and stop | PASS |

## Approved scope (Phase 1)

- Windows 11, Python 3.12, CPU-only inference (no GPU experiments).
- Primary provider: local Ollama at `http://127.0.0.1:11434`, existing `llama3.2:latest`; no model downloads/changes.
- LM Studio optional explicitly selected alternative; not required for release; never modify OpenCode config or inference services.
- Cloud AI and remote access disabled. No Phase 2 features: no tools, planning, actions, shell, files, voice, SQLite, startup, servers, remote, deployment.
- Approved: create/reuse `.venv` and install Phase 1 dependencies (`customtkinter`, `httpx`, `pydantic` v2, `psutil`, `python-dotenv`; dev `pytest`, `ruff`) with transitive/build deps. No global installs, no elevation, no system config changes.
- Minimal CustomTkinter desktop UI, English labels, EN/HI/Hinglish chat, in-RAM recent turns only.
- Chat only: no tool definitions sent; model output is inert data; unexpected tool calls rejected as unsupported; system prompt says chat-only.
- Runtime local only: only intended loopback origin; reject alternate hosts, credentials, redirects, env proxies; verified local models only; reject remote-backed/unknown identifiers.
- Never unload/reconfigure/terminate inference services; never load a second heavy model alongside another; live test opt-in only.
- Preserve all existing work (Phase 0.1 uncommitted files). No reset/clean/checkout-overwrite/stash/format unrelated files/commit/push. Avoid reading secrets/private logs/credentials/unrelated folders.

## M0 — Baseline (PASS)

- Repository root: `D:\Project Work\sunday`; branch `main`; revision `4d7f8dc` (single commit).
- `git status --short`: 11 modified (`.env.example`, `AGENTS.md`, `README.md`, `docs/ARCHITECTURE.md`,
  `docs/BLUEPRINT.md`, `docs/DECISIONS.md`, `docs/PHASE_STATUS.md`, `docs/SECURITY.md`,
  `docs/SYSTEM_REPORT.md`, `docs/TEST_MATRIX.md`, `pyproject.toml`) and 9 untracked (`docs/CLOUD_ARCHITECTURE.md`,
  `docs/MODEL_BENCHMARK.md`, `docs/PHASE_0_1_PROGRESS.md`, `docs/REMOTE_ACCESS.md`, `docs/ROADMAP.md`,
  `docs/phase0_1_lmstudio_bench.json`, `docs/phase0_1_lmstudio_bench_ctx32768_par4.json`,
  `docs/phase0_1_ollama_bench.json`, `scripts/phase0_1_bench.py`) — matches Phase 0.1 handoff; treated as user work.
- No `.venv` present. `py -3.12 --version` → Python 3.12.10. `docs/SUNDAY_Phase_1_Master_Prompt.md` absent (prompt supplied in chat).
- Existing `src/sunday`: `__init__.py` markers only; `tests/{unit,integration,security,e2e}` contain only `.gitkeep`.
- Docs conflict noted: older Phase 0 sections say LM Studio is the default provider; Phase 0.1 amendment
  (ARCHITECTURE §11-§12, DECISIONS PD-004..PD-025, MODEL_BENCHMARK, README, AGENTS) is authoritative:
  **Ollama-first, LM Studio optional, cloud off**. Phase 0 evidence files untouched.
- Current Ollama metadata (read-only): `llama3.2:latest`, digest `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`
  (prefix `a80c4f17acd5` matches Phase 0.1), 2,019,393,189 bytes, Q4_K_M, 3.2B, family llama. `/api/ps`: no model loaded.
- Current LM Studio state: `huihui-qwen3-4b-instruct-2507-abliterated` loaded at ctx 8192; free RAM ~4.8 GB.
  Therefore a live Ollama generation test would load a second heavy model beside it → **defer live test** to the
  opt-in standalone smoke script; do not unload LM Studio or interrupt the session.
- Files planned to change: `pyproject.toml`; new `src/sunday/__main__.py`, `src/sunday/core/{config,errors}.py`,
  `src/sunday/brain/providers/{__init__,base,ollama,mock}.py`, `src/sunday/brain/context.py`,
  `src/sunday/brain/session.py`, `src/sunday/ui/{theme,app}.py`; tests under `tests/unit`, `tests/security`,
  `tests/integration`; `scripts/phase1_live_smoke.py`; docs (`PHASE_1_PROGRESS.md`, `README.md`,
  `docs/PHASE_STATUS.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`, `docs/ROADMAP.md`).
- LM Studio adapter: **explicitly deferred** (optional, unverified; setting `SUNDAY_PROVIDER=lmstudio` or
  `SUNDAY_LMSTUDIO_ENABLED=true` fails with a clear config error, never falls back).

## M1 — Isolated build and launch (PASS)

- `.venv` created with `py -3.12 -m venv .venv` → Python 3.12.10 (`D:\Project Work\sunday\.venv\Scripts\python.exe`).
  No global installs, no elevation, no system setting changes.
- Installed with `python -m pip install -e ".[dev]"` (project-local only):
  `customtkinter 5.2.2`, `httpx 0.29.0`, `pydantic 2.14.4`, `psutil 7.2.2`, `python-dotenv 1.2.4`,
  `pytest 8.4.2`, `ruff 0.17.8`, `sunday 0.0.0` (editable); transitive `anyio 4.16.0`, `httpcore 1.0.9`,
  `darkdetect 0.8.0`, `packaging 26.4`, etc.
- `pip check` → `No broken requirements found.`
- `pyproject.toml`: runtime deps, `dev` extra (`pytest`, `ruff`), ruff config (`E,F,I,UP,B,S`, ignore `S101`,
  line length 100), pytest config (`-m 'not live'`, `live` marker, `--capture=no` - see caveat below).
- `.env.example` updated with Phase 1 variables; stale Phase 0 Ollama timeout/ctx/keep-alive vars removed.
- Entry point `src/sunday/__main__.py`: validates settings first (config error → exit code 2), then launches the UI.
  No server, autostart, runtime data directories, or background process created.

## M2 — Provider boundary and model readiness (PASS offline/mock)

Implemented:
- `src/sunday/core/errors.py`: typed error hierarchy (`ConfigError`, `ProviderError` subclasses
  `ProviderUnavailable`, `ProviderTimeout`, `ProviderHTTPError`, `ProviderProtocolError`,
  `ProviderUnsupportedResponse`, `StreamIncompleteError`, `ProviderCancelled`, `ModelMissingError`,
  `ModelNotVerifiedError`; `EmptyMessageError`, `SessionBusyError`, `ContextBudgetError`, `SundayError`).
- `src/sunday/core/config.py`: Pydantic v2 `Settings`; only `http://127.0.0.1:11434` accepted (no credentials,
  path/query/fragment, other host/port, or https); only verified model map `llama3.2:latest -> a80c4f17acd5`;
  rejects `-cloud`/`:cloud`/any `cloud` identifier; rejects `SUNDAY_PROVIDER=lmstudio` (clear deferred error),
  cloud/remote enable flags, invalid numbers/booleans; `mock` must be explicitly selected; never silently falls back.
- `src/sunday/brain/providers/base.py`: common `ChatProvider` interface (`check_status`, `list_local_models`,
  `stream_chat`, `close`, capabilities, display name, `CancelToken`, `ChatRequest`, `LocalModel`,
  `ProviderState`, `ProviderStatus`).
- `src/sunday/brain/providers/ollama.py`: strict loopback client (`trust_env=False`, `follow_redirects=False`),
  bounded health timeout, model digest verification, `/api/tags` + `/api/ps` readiness states
  (`ready` / `unloaded` / `model_missing` / `model_unverified` / `server_unavailable`), NDJSON streaming with
  incremental UTF-8 decoding, text-only chunks, rejects tool-call payloads as `ProviderUnsupportedResponse`,
  distinct timeout/disconnect/HTTP/protocol errors, cancellation, no tools sent, no prompt/response logging.
- `src/sunday/brain/providers/mock.py`: explicit test-only `MockProvider` (`display_name` marks mock/test-only).
- `src/sunday/brain/context.py`: conservative token estimate (ASCII + Devanagari), 4096 total budget,
  system prompt + output reserve accounted, oldest complete turn pairs dropped first, oversized current
  message rejected with `ContextBudgetError` (never truncated silently).
- `src/sunday/brain/session.py`: in-RAM conversation history only, single-flight generation, cancellation,
  stale-event request-id guard, history bounded by `max_history_turns`, partial/cancelled/failed replies kept
  out of context, `clear()`, `close()` cancels worker promptly; `create_provider` never falls back.

Evidence: offline tests only (`tests/unit/test_config.py`, `test_context.py`, `test_ollama_provider.py`,
`tests/security/test_phase1_security.py`) using `httpx.MockTransport`; real Ollama generation NOT_RUN (see M5).
A mock test is not evidence that the real provider works end-to-end.

## M3 — Streaming and session control (PASS offline/mock)

- Streaming chunks flow from `OllamaProvider.stream_chat` → `ChatSession` worker thread → `queue.Queue` →
  UI pump (50 ms `after` loop); only text chunks appended.
- Duplicate send while busy rejected (`SessionBusyError`); Stop cancels the active request and marks the reply
  `[Incomplete reply — stopped before completion; not saved to context.]`; Clear removes history and discards
  late/stale events by request-id; errors surface typed messages, preserve the user's draft when the composer is
  empty, and never auto-retry mutations or report success on failure.
- Unexpected tool-call responses are rejected as unsupported and never executed or rendered as actions.
- All model output is rendered as inert text in a disabled `CTkTextbox`; no link opening, no clipboard/system
  integration, no tool definitions sent; system prompt states chat-only and forbids claiming actions.

## M4 — Minimal CustomTkinter desktop (PASS)

Implemented `src/sunday/ui/{theme,app}.py`:
- Dark navy/cyan CustomTkinter window `SUNDAY — Local Chat (Phase 1)`, English labels.
- Header: provider name, read-only status (`Checking…`, `Ready`, `Available (model not loaded)`,
  `Server unavailable`, `Model missing`, `Model not verified`, `Generating…`, `Cancelling…`, `Cancelled`,
  `Error`), detail line, Retry button (health check only).
- Transcript (read-only), inline error banner, multiline composer (Enter sends, Shift+Enter newline),
  Send / Stop / Clear buttons, short hint line.
- Health check runs in a worker thread; UI updates only via the pump; `close()` cancels the pump, cancels the
  session worker, destroys the window; `WM_DELETE_WINDOW` bound to `close()`.
- No tray, no settings screen, no tools/permissions panel, no voice, no persistence (Phase 2+).
- Real manual launch (default `SUNDAY_PROVIDER=ollama`, read-only health check against running Ollama with
  LM Studio resident): window appeared with title `SUNDAY — Local Chat (Phase 1)`; `WM_CLOSE` → clean exit code 0;
  no stderr output. Screenshot: not captured (not required); status text verified in tests and manual launch.

## M5 — Verify and measure (PASS offline/mock + manual; live generation NOT_RUN/BLOCKED)

### Automated checks (offline, mock/mock-transport; 2026-12-21)

| Check | Command | Result |
|---|---|---|
| Dependency consistency | `.\.venv\Scripts\python.exe -m pip check` | PASS - `No broken requirements found.` |
| Unit + security tests | `.\.venv\Scripts\python.exe -m pytest` | PASS - **83 passed** in ~5.9 s (run count: 83 = config 38, context 5, ollama 14, session 9, ui 9, security 8) |
| Stability reruns | 12 consecutive full `pytest` runs after `--capture=no` mitigation | PASS - 0 failures / 12 runs (earlier intermittent Tk capture issue, see caveat) |
| Lint | `.\.venv\Scripts\python.exe -m ruff check src tests scripts\phase1_live_smoke.py` | PASS - `All checks passed!` |
| Format check | `.\.venv\Scripts\python.exe -m ruff format --check src tests` | PASS - `26 files already formatted` |
| Opt-in live script guard | `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py` | Expected refusal: exit 2, `{"ok": false, "error": "Refusing live run: LM Studio has a loaded model (huihui-qwen3-4b-instruct-2507-abliterated). Unload it first; only one heavy local model at a time."}` |

Required offline/mock test cases covered (see `docs/TEST_MATRIX.md` §5 for IDs):
1. App launches/renders with MockProvider and health check reports ready (mock clearly labelled).
2. Send streams reply and updates in-RAM history.
3. Duplicate send blocked while busy; Stop marks incomplete and next send works.
4. Clear removes context and discards stale output.
5. Error shows inline message, preserves draft, Retry recovers.
6. Oversized message warns (`ContextBudgetError`) and keeps draft.
7. Hindi/Hinglish/multiline rendering and Enter/Shift+Enter handlers.
8. Desktop starts with Ollama unavailable and recovers on Retry (stateful mock transport).
9. Close during generation is quick and clean.
10. Provider/config/security boundary tests: strict loopback origin, proxy/redirect rejection, verified model
    digest, `-cloud`/unknown model rejection, no silent fallback to mock/cloud, tool-call response rejected,
    inert command text, no chat content in logs, context budget trimming/rejection, cancellation/stream errors.

### Manual GUI launch and resource measurements (2026-12-21, CPU-only, default `SUNDAY_PROVIDER=ollama`)

- Launched separately from pytest: `.\.venv\Scripts\python.exe -m sunday` (default env). The venv launcher
  spawns the real `python.exe` child; window belongs to the child process.
- Window: title `SUNDAY — Local Chat (Phase 1)`; visible; responsive; Ollama read-only health check only
  (`/api/tags`, `/api/ps`); no generation started (LM Studio Qwen resident).
- Idle working set of app process: **54.3 MB** (private 33.2 MB) → PASS target `< 250 MB`.
- Idle system free RAM: **4.62 GB** (4.52 GB before launch) → above 1.5 GB low-memory threshold; no warning
  expected. (Low-memory warning UI itself is a future P8 design item, not implemented in Phase 1.)
- UI feedback latency (`_on_send()` call through status `Generating…` + user message rendered + Send disabled,
  measured in-process with MockProvider in a withdrawn window, 8 samples): min 10.03 ms, median **11.66 ms**,
  max 22.51 ms → PASS target `< 100 ms`. Caveat: measured with MockProvider and `update_idletasks()`; not a
  real mouse click and not live model TTFT (live TTFT NOT_RUN).
- Clean close: `WM_CLOSE` → exit code 0, empty stderr.

### Live Ollama smoke test (PASS - user-run, 2026-12-21)

- Required: 3 synthetic prompts (binary search explanation in EN, HI, Hinglish), TTFT/total, cold/warm,
  provider peak RSS and free RAM.
- Initially **NOT_RUN** while LM Studio's model was resident. The user later ran the opt-in script with
  LM Studio unloaded; evidence is preserved in `docs/phase1_live_smoke.json`.
- Result: **PASS** - all 3 prompts returned text (`all_ok: true`): EN cold TTFT 6.71 s / total 13.833 s;
  HI warm TTFT 0.536 s / total 19.992 s; Hinglish warm TTFT 0.403 s / total 6.839 s. Provider peak
  process RSS 2887 MB; minimum free RAM 6.65 GB (above the 1.5 GB threshold); free RAM before 9.08 GB.
- Command: `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py --out docs\phase1_live_smoke.json`
- Historical Phase 0.1 Ollama benchmark numbers remain separate and are not combined with these.

### Caveats

- **Python 3.12 / Tk test capture flakiness**: with pytest's default output capture on Windows, repeated
  full-suite runs intermittently failed at `Tk.__init__` with `_tkinter.TclError` (`invalid command name
  "tcl_findLibrary"` / "Can't find a usable init.tcl"), even with CustomTkinter global trackers reset and Tk
  roots explicitly destroyed. Adding `--capture=no` to `pyproject.toml` pytest `addopts` eliminated the
  failures in 12 consecutive full-suite runs (and 15 UI-only runs). `caplog` still captures logs. This is a
  test-harness workaround, not a product fix; if it recurs, rerun with `-s`/`--capture=no` and investigate.
- UI tests reset CustomTkinter `ScalingTracker`/`AppearanceModeTracker` state and clear `tkinter._default_root`
  in teardown; `SundayApp.close()` cancels the pump job and destroys the window.
- `--capture=no` makes pytest output noisier (test prints appear); acceptable for Phase 1.

## M6 — Handoff and stop (PASS)

- Docs updated: `README.md` (Phase 1 runnable status, setup, launch, opt-in live smoke, limitations),
  `docs/TEST_MATRIX.md` (Phase 1 executed tests §5 + R-12/R-16..R-19 mapping), `docs/PHASE_STATUS.md`,
  `docs/DECISIONS.md` (Phase 1 decisions/deferrals/caveats), `docs/ROADMAP.md` (P1 status),
  `AGENTS.md` (Phase 1 approval line updated), this checkpoint.
- Phase 0/0.1 evidence files preserved untouched: `docs/phase0_*`, `docs/phase0_1_*`,
  `docs/PHASE_0_1_PROGRESS.md`, `scripts/phase0*.py`, `docs/SYSTEM_REPORT.md` Phase 0 sections.
- No secrets, API keys, private prompts/responses, logs, audio, DBs or model files added; no `.env` created;
  no commit, push, reset, stash, checkout-overwrite, or unrelated formatting.
- No Phase 2 features implemented (no tools/planning/executor/safety engine/approvals/Windows/Brave/voice/
  SQLite/autostart/remote/deployment). No inference service was unloaded, loaded, reconfigured or terminated.
- Final Phase 1 status at handoff: **CONDITIONAL**. It was later upgraded to **PASS** (2026-12-21) after the
  user ran the opt-in live Ollama smoke (EN/HI/Hinglish all ok; `docs/phase1_live_smoke.json`). The LM Studio
  adapter remains deferred/unverified. Phase 2 was subsequently approved and completed separately
  (`docs/PHASE_2_PROGRESS.md`).

## Blockers / approvals

- Live Ollama generation test: **resolved** - the user unloaded LM Studio and ran
  `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py --out docs\phase1_live_smoke.json`; it passed.
- Phase 2 was approved afterwards and completed; Phase 3 is not approved. No commit/push.
