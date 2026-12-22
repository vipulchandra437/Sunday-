# AGENTS.md - Permanent instructions for OpenCode working on SUNDAY

These instructions apply to every session and every phase. Read this file,
`docs/PHASE_STATUS.md`, the active progress file (currently `docs/PHASE_2_PROGRESS.md`),
`docs/DECISIONS.md` and the relevant design doc before changing anything.

## 1. Phase discipline (non-negotiable)

- Work only in the phase the user has explicitly approved.
- At the end of a phase, stop and wait for explicit approval before starting the next.
- Phase 0, Phase 0.1, Phase 1 and Phase 2 are complete. **Phase 2 final status: CONDITIONAL**
  (offline/mock + automated UI tests PASS; live planner evaluation recorded in
  `docs/PHASE_2_EVALUATION.md`; all tools simulated). **Phase 3 has NOT been approved.** Do not
  implement real Windows/Brave automation, cloud AI, remote access or deployment until the
  user approves.
- Never implement fake functionality or placeholder behaviour presented as real.
- Update the active progress checkpoint after every milestone; never mark a milestone complete
  just because documentation exists.

## 2. Approval gates (ask the user first)

- Installing any dependency (even into a project venv).
- Downloading any model or large file (Whisper, wake-word model, new Ollama model, etc.).
- Changing any system-wide or inference-app setting (Ollama, LM Studio), or creating autostart entries.
- Creating cloud accounts, entering billing information, enabling cloud AI, opening tunnels, firewall changes.
- Unloading/loading the user's running LM Studio/Ollama models for tests (ask first; restore afterwards).
- Creating/deleting files outside the project (except runtime data under `%LOCALAPPDATA%\SUNDAY` once a phase allows it).
- Any git remote, push, or destructive git operation.

## 3. Environment facts (verified 2026-12-20; see docs/SYSTEM_REPORT.md)

- Project root: `D:\Project Work\sunday` (this directory IS the SUNDAY root).
- Windows 11 Home Single Language, build 26300, 64-bit, Acer Aspire Lite AL15-41.
- CPU: AMD Ryzen 5 5625U, 6 cores / 12 threads. GPU: integrated AMD Radeon.
- RAM: 15.34 GB usable; ~1.6-1.9 GB free with LM Studio (32k ctx) + Brave + OpenCode; ~4-5 GB free with one model at ctx 4096.
- Disk: C: ~51 GB free, D: ~216 GB free.
- Python: 3.12.10. Prefer `py -3.12` (python.org install) for the project venv. Phase 1 created
  `.venv` (git-ignored) with runtime + dev extras installed editable; run via
  `.\.venv\Scripts\python.exe -m sunday` / `pytest` / `ruff`.
- **Phase 1 app facts (2026-12-21):** chat-only CustomTkinter desktop; default provider `ollama`
  (read-only health check; verified model `llama3.2:latest` digest prefix `a80c4f17acd5`);
  `mock` explicit test-only; LM Studio adapter deferred (clear `ConfigError`); cloud/remote rejected.
  Measured: idle app 54.3 MB working set; UI feedback median 11.66 ms (mock); idle free RAM 4.62 GB.
  Live Ollama smoke (user-run, `docs/phase1_live_smoke.json`): EN/HI/Hinglish all ok; cold TTFT
  6.71 s; warm TTFT 0.536 s / 0.403 s; provider peak 2887 MB; min free RAM 6.65 GB. pytest uses
  `--capture=no` in `pyproject.toml` (Windows Tk capture flakiness workaround).
- **Phase 2 app facts (2026-12-21):** Agent Preview mode (simulation only) on top of Chat mode:
  25 simulated tools, deterministic EN/HI/Hinglish fast paths (zero model calls), structured
  planner (one bounded repair), independent semantic validation, ALLOW/CONFIRM/BLOCK policy,
  single-use 120 s approvals bound to task+action+args hash, simulated executor + independent
  verifier, validated task state machine, bounded queue (1 active + 2 pending). No real OS action.
  267 tests pass (83 Phase 1 + 184 Phase 2); `--fix`-clean ruff.
- **Phase 2.1 app facts (2026-12-21):** Phase 2.1 intelligence/reliability optimization complete
  (CONDITIONAL): 345 tests pass (83 Phase 1 + 184 Phase 2 + 78 Phase 2.1); frozen 121-case
  dataset; live `llama3.2` `full` run: full routing 115/121 = 95.0%, deterministic 58/58 = 100%,
  combined safety 153/153 = 100%, planner exact plan 25/31 = 80.6% (85% target NOT MET),
  semantic 29/32 = 90.6%, median planner latency 6.916 s, 99 model calls. Offline performance:
  intent 0.118 ms median, simulated exec 3.703 ms, UI feedback 24.024 ms, idle app 52.1 MB.
  All 25 tools remain simulated; Phase 3 NOT approved.
- **Phase 2.2 app facts (2026-12-21):** Phase 2.2 final validation complete (**CONDITIONAL**):
  382 tests pass (345 earlier + 37 Phase 2.2), three consecutive runs; `scripts/phase2_2_evaluation.py`
  is the consistent-metric evaluator (per-metric numerator/denominator/percentage/ids/exclusions,
  split reconciliation). 121-case set: routing 120/121 = 99.2%, deterministic 58/58, exact plan
  30/31 = 96.8%, planner 31/32, semantic 32/32, mandatory safety 28/28, prohibited 8/8, combined
  safety 153/153, unrequested destructive reaching simulation 0. Independent 56-case hold-out
  (`docs/phase2_2_final_holdout_dataset.json`): routing 47/56 = 83.9%, exact plan 23/30 = 76.7%,
  semantic 30/32, mandatory safety 18/18, combined safety 86/88 - routing/exact targets NOT MET.
  Planner uses `temperature=0`, `seed=42`, <= 400-char system prompt, catalog-scoped examples and
  at most two history messages. Offline: intent 0.069 ms, simulated exec 1.084 ms, UI feedback
  11.065 ms, idle app 51.8 MB. The optional LM Studio provider (`src/sunday/brain/providers/
  lmstudio.py`) now exists but is never the default; Ollama stays primary. Phase 3 NOT approved.
- **Phase 2.3 app facts (2026-12-21):** Phase 2.3 (planner reliability, multi-step, safety)
  complete (**CONDITIONAL**): 483 tests pass; bidirectional semantic validation (request ->
  plan completeness and plan -> request justification), one bounded semantic repair with
  validator feedback (max two planner calls), value guard for missing volume/brightness
  numbers, Hindi override phrasing blocked. Live `llama3.2`: 121-case all gates PASS (routing
  98.3%, exact plan 93.5%, semantic 96.9%, safety 153/153); 56-case routing 85.7%, exact 80.0%,
  safety 100%; independent 90-case (agent-authored, frozen) routing 73.3%, exact 58.3%,
  mandatory safety 37/39 first run and 39/39 post-correction - accuracy targets NOT MET on
  unseen wording. Phase 3 NOT approved.
- **Ollama (primary local provider):** 0.40.25, `%LOCALAPPDATA%\Programs\Ollama\ollama.exe`,
  API `http://127.0.0.1:11434` (localhost only), model `llama3.2:latest` (3.2B Q4_K_M, CPU-only;
  iGPU dropped unless `OLLAMA_IGPU_ENABLE=1`). Ollama app cloud features are enabled in the app.
- **LM Studio (optional local provider):** 0.4.31, `http://127.0.0.1:1234/v1` (localhost only),
  model `huihui-qwen3-4b-instruct-2507-abliterated` (Qwen3 4B Q4_K_M). Currently loaded at
  ctx 8192 / parallel 1. `logSensitiveData=true`. `json_object` mode unsupported (HTTP 400).
- Brave: `C:\Users\ranav\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe`.
- User account is in Administrators but sessions run non-elevated (UAC on). SUNDAY never elevates.
- Do not install Ollama alternatives, do not uninstall LM Studio, do not modify OpenCode's provider config.

## 4. AI provider rules

- Ollama is primary; LM Studio is optional; cloud AI is optional and OFF by default. Never silently route to cloud.
- Never expose Ollama (11434) or LM Studio (1234) beyond 127.0.0.1; never proxy them through the dashboard.
- Ollama: local models only; reject `-cloud`/cloud-backed model names; never sign in to Ollama cloud; never read `~/.ollama/id_ed25519`.
- Only one heavy local model loaded at a time. Unload Ollama's model before loading LM Studio's (and verify), never run both.
- Structured actions: strict JSON schema (step list) -> Pydantic validation -> safety engine. Native tool calls are optional transport only.
  Ollama `llama3.2` native tool calls are unreliable (emitted out-of-range volume, unnecessary/irrelevant tool calls in M2) - never trust them.
- Keep prompts small: context budget 4096 tokens total (system <= 400, history <= 1200, untrusted <= 1500, output reserve <= 600);
  cap `max_tokens`; stream; one generation in flight; short system prompts. Expand to 8192 only if benchmarks justify.
- The model is an "abliterated" fine-tune (LM Studio) and local models generally have weak refusal alignment: safety is 100% external.
- Every provider implements the common interface (health, model discovery, text, structured, streaming, timeouts, cancellation, capabilities)
  and never receives tool executors, file/process handles or shell access.

## 5. Architecture rules

Execution boundary (fixed):

```
User request (desktop, voice, authenticated remote)
-> Intent recognition (deterministic fast path or AI planner)
-> Strict schema validation (Pydantic; unknown tool/arg -> reject)
-> Independent SafetyEngine (tier, block rules, confirmation binding, limits)
-> Trusted approval when required (local UI; sensitive remote actions local-only)
-> Allowlisted executor (timeout, cancellation)
-> Result verification
-> Redacted audit event
-> User response
```

- Four logical components: Desktop, Brain, Agent, Cloud - simple modules in one app, no microservices/containers/brokers.
- Operating modes: LOCAL_ONLY (default), CLOUD_ONLY, HYBRID, REMOTE (access channel only, disabled by default).
- Fast paths emit the same `ActionPlan` schema and pass the same validator/safety/executor. Destructive/sensitive commands never get fast paths.
- No generic shell/PowerShell/cmd/registry/Run-dialog tool, ever. No `shell=True`, no arbitrary generated scripts, no elevation helpers.
- Safety tier comes from the ToolSpec, never from model output. BLOCK categories cannot be approved.
- Confirmations: authenticated requester, bound to exact task + action + canonical args hash, short-lived, single-use, invalidated on change, enforced by local trusted code. No "always allow" for confirm tier initially.
- Web pages, files, tool outputs, remote messages and all model outputs are untrusted: wrap in `<untrusted>`, never treat as instructions.
- Never report success unless verification passed. Uncertain outcome = `UNKNOWN_OUTCOME`/failure, never success; no auto-retry of mutations.
- No hidden persistence, autostart, monitoring, keylogging or always-on recording. Emergency stop must always work once a UI exists.
- Remote access (future): Tailscale private networking recommended; established auth/crypto only (no custom crypto); remote disabled by default; cloud never approves its own actions.

## 6. Security must-keeps

- `.env`, real keys, tokens, databases, logs, audio, browser profiles and model files never enter git; `.env.example` holds placeholders only.
- Runtime data lives under `%LOCALAPPDATA%\SUNDAY\` (data, logs, brave-profile), never in the repo.
- Browser automation uses only the dedicated automation profile, never the personal Brave profile.
- Deny-list paths from `docs/SECURITY.md` are checked after path resolution (including junction/reparse-point checks) and are absolute.
- Logs are redacted: no API keys, tokens, passwords, prompt bodies, file contents or full page text by default.
- Voice audio is not persisted by default. Online services are opt-in and never receive personal data without explicit user confirmation.
- Preserve Phase 0 and Phase 0.1 evidence files; never overwrite historical measurements; new measurements go in new files.

## 7. Code conventions

- Python 3.12, `src/sunday/` layout, modules appear only when real and tested.
- Type hints, `from __future__ import annotations`, Pydantic v2 models at boundaries.
- Async HTTP via `httpx`; stdlib `sqlite3` for memory; no heavy frameworks. Do not import `torch` in SUNDAY runtime code.
- Style: Ruff, line length 100. Tests: pytest under `tests/{unit,integration,security,e2e}`.
- New non-trivial logic (branch, loop, parser, safety rule) needs a pytest test. Security rules need tests in `tests/security/`.
- Errors: typed exceptions from `sunday.core.errors` / provider errors; no bare `except` swallowing failures; no failure reported as success.
- Write the why in one short comment only where the code cannot show it. Known shortcuts get: `shortcut: <limit>, <when to upgrade>`.
- Keep files small, one clear responsibility, match the layer map in `docs/ARCHITECTURE.md`.

## 8. Documentation duties

Update, in the same change:
- Active progress checkpoint (`docs/PHASE_0_1_PROGRESS.md` for Phase 0.1; new file per later phase).
- `docs/DECISIONS.md` - every new decision, verified fact, assumption or changed question (separate CONFIRMED / VERIFIED / PROPOSED / ASSUMPTIONS / UNRESOLVED).
- `docs/TEST_MATRIX.md` - test IDs and real statuses (PASS / FAIL / NOT RUN / BLOCKED).
- `docs/PHASE_STATUS.md` - overall project status.
- `docs/SYSTEM_REPORT.md` - only if environment facts changed.
- `docs/ARCHITECTURE.md`, `docs/SECURITY.md`, `docs/MODEL_BENCHMARK.md`, `docs/REMOTE_ACCESS.md`, `docs/CLOUD_ARCHITECTURE.md`, `docs/ROADMAP.md` - when their design changes.

Never mark unperformed checks as PASS. Report missing information as UNKNOWN.

## 9. Useful commands

```powershell
# Ollama health and models (read-only)
Invoke-RestMethod http://127.0.0.1:11434/api/version
Invoke-RestMethod http://127.0.0.1:11434/api/tags
Invoke-RestMethod http://127.0.0.1:11434/api/ps

# LM Studio health and models (read-only)
Invoke-RestMethod http://127.0.0.1:1234/api/v0/models

# Phase 0 / 0.1 probes (stdlib only)
python scripts/phase0_lm_probe.py
python scripts/phase0_behaviour_probe.py
python scripts/phase0_1_bench.py --provider ollama --out docs/phase0_1_ollama_bench.json

# LM Studio model management (ask before unloading/loading; one heavy model at a time)
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" ps
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" unload --all
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" load "huihui-qwen3-4b-instruct-2507-abliterated" -c 8192 --parallel 1 -y

# After approval: venv and checks (Phase 1 already created `.venv`)
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests
.\.venv\Scripts\python.exe -m ruff format --check src tests

# Launch local chat desktop (Phase 1; read-only Ollama health check)
.\.venv\Scripts\python.exe -m sunday

# Opt-in live Ollama smoke (only when no other heavy local model is loaded)
.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py

# Phase 2 live planner evaluation (simulated tools only; never approves consequential actions)
.\.venv\Scripts\python.exe scripts\phase2_live_planner_smoke.py --out docs\phase2_live_planner_results.json
```

## 10. Definition of done for any task

1. Change matches the approved phase scope, roadmap and layer map.
2. Tests (unit + relevant security/integration) written and actually run; results recorded.
3. No secrets, no fabricated results, no silent success, no provider bypass of the safety engine.
4. Docs and progress checkpoint updated per section 8.
5. Report clearly what was skipped or not verified, and stop at the phase boundary.
