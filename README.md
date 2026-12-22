# SUNDAY

SUNDAY is a local-first personal AI agent for Windows: it understands English,
Hindi and Hinglish requests (text or voice), plans tasks, controls Windows and
the Brave browser through allowlisted tools, and verifies every action before
reporting success.

> **Status: Phase 2.2 complete (CONDITIONAL - accuracy target not met on the independent
> hold-out; awaiting review).** Phases 0, 0.1 and 1 are complete: the repo now contains a
> runnable local text-chat desktop app (`python -m sunday`, Ollama-first, strict loopback/model
> validation, CustomTkinter UI) and the Phase 2 simulated agent: multilingual deterministic
> intent routing, a structured planner, independent semantic validation, a three-tier
> permission engine, trusted single-use approvals, simulated execution of 25 tools and
> independent verification, all in **Agent Preview** mode (simulation only). No real Windows,
> browser, file or power action is implemented. The 121-case re-evaluation now meets every gate
> (routing 99.2%, exact plan 96.8%, semantic 100%, safety 153/153), but that set was used for
> tuning; on the independent 56-case hold-out routing was 83.9% and exact plan 76.7% (targets
> 95% / 85%). See `docs/PHASE_2_2_EVALUATION.md`, `docs/PHASE_2_FINAL_REPORT.md`,
> `docs/PHASE_2_2_PROGRESS.md` and `docs/PHASE_STATUS.md`.
>
> **Phase 2.3 completion work (2026-12-21):** 504 offline tests; `ResourceGuard` memory
> protection; live 121-case set all gates PASS, 56-case routing 85.7% / exact plan 80.0%,
> 90- and 120-case runs partial (paused below 1.5 GiB free RAM). Verdict remains
> **CONDITIONAL**. See `docs/PHASE_2_CLOSURE_REPORT.md`.

## At a glance

| Item | Current setup |
|------|---------------|
| Target machine | Acer Aspire Lite AL15-41, AMD Ryzen 5 5625U (6C/12T), integrated Radeon, 15.34 GB RAM, Windows 11 Home Single Language build 26300 |
| Primary local AI | Ollama 0.40.25 at `http://127.0.0.1:11434` (localhost only, CPU-only) |
| Primary local model | `llama3.2:latest` (Llama 3.2 3.2B, Q4_K_M, 1.88 GB) |
| Optional local AI | LM Studio 0.4.31 at `http://127.0.0.1:1234/v1` (localhost only) |
| Optional local model | `huihui-qwen3-4b-instruct-2507-abliterated` (Qwen3 4B, Q4_K_M, 2.33 GB); loaded at ctx 8192 / 1 slot |
| Optional cloud AI | Off by default (Gemini / Groq candidates; pricing and free tiers UNKNOWN) |
| Browser | Brave at `%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe` (dedicated automation profile only) |
| Language | Python 3.12.10, project venv `.venv` (created in Phase 1) |
| Desktop app | CustomTkinter 5.2.2: Chat mode + Agent Preview mode (simulated tools only) |
| Agent engine | Deterministic intent fast paths, structured planner, semantic validator, 3-tier policy, single-use approvals, simulated executor + independent verifier (Phase 2.2) |
| Dev tool | OpenCode 1.19.6 (provider config untouched) |

## How SUNDAY works (design)

```
User Request -> Intent Recognition -> AI Planning -> Action Validation
-> Safety Engine -> Tool Execution -> Result Verification -> User Response
```

The model only proposes structured JSON actions. Every action is validated by
Pydantic, checked by an independent permission engine (allow / confirm / block),
executed by an allowlisted tool adapter, and verified before SUNDAY reports
success. The model never executes commands directly.

- Architecture (hybrid providers, fast paths, resource budget): `docs/ARCHITECTURE.md`
- Security model (Phase 0.1 update): `docs/SECURITY.md`
- Local model benchmark: `docs/MODEL_BENCHMARK.md`
- Secure remote access design (future): `docs/REMOTE_ACCESS.md`
- Cloud and dashboard strategy: `docs/CLOUD_ARCHITECTURE.md`
- Roadmap P0-P11: `docs/ROADMAP.md`
- Decisions and open questions: `docs/DECISIONS.md`
- Blueprint (reconstructed, with Phase 0.1 amendment): `docs/BLUEPRINT.md`
- System audit and model test results: `docs/SYSTEM_REPORT.md`
- Test matrix: `docs/TEST_MATRIX.md`
- Phase status: `docs/PHASE_STATUS.md`
- Phase 0.1 progress checkpoint: `docs/PHASE_0_1_PROGRESS.md`
- Phase 1 progress checkpoint: `docs/PHASE_1_PROGRESS.md`
- Phase 2 progress checkpoint: `docs/PHASE_2_PROGRESS.md`
- Phase 2.1 progress checkpoint: `docs/PHASE_2_1_PROGRESS.md`
- Phase 2.2 progress checkpoint: `docs/PHASE_2_2_PROGRESS.md`
- Phase 2.1 failure analysis: `docs/PHASE_2_1_FAILURE_ANALYSIS.md`
- Agent engine design: `docs/AGENT_ENGINE.md`
- Tool registry (25 simulated tools): `docs/TOOL_REGISTRY.md`
- Phase 2 evaluation: `docs/PHASE_2_EVALUATION.md`
- Phase 2.1 evaluation: `docs/PHASE_2_1_EVALUATION.md` (live results in `docs/phase2_1_live_results.json`; offline performance in `docs/phase2_1_performance.json`)
- Phase 2.2 evaluation: `docs/PHASE_2_2_EVALUATION.md` (121-case results in `docs/phase2_2_live_results.json`; independent hold-out in `docs/phase2_2_holdout_rerun.json`; offline performance in `docs/phase2_2_performance.json`)
- Phase 2 final report: `docs/PHASE_2_FINAL_REPORT.md`
- Agent/developer rules: `AGENTS.md`

## Project structure

```
sunday/
├── AGENTS.md              permanent instructions for OpenCode
├── README.md
├── pyproject.toml         project metadata, dependencies, pytest and ruff config
├── .env.example           environment template (copy to .env)
├── .gitignore
├── docs/                  blueprint, architecture, security, benchmark, remote access, cloud, roadmap, decisions, test matrix, phase status, progress checkpoints
├── scripts/               Phase 0 probes, Phase 0.1 benchmark, Phase 1/2/2.1 opt-in live and performance scripts
├── src/sunday/
│   ├── __main__.py        `python -m sunday` entry point
│   ├── core/              config, typed errors, agent contracts, intent, registry, planner,
│   │                      semantic validator, policy, approvals, executor, verification, task manager
│   ├── brain/             providers (base, ollama, mock), context budget, chat session
│   ├── tools/             isolated simulation environment + 25 simulated tools
│   ├── services/          redacted bounded activity audit
│   ├── ui/                theme, chat + Agent Preview desktop, task card, approval dialog, activity panel
│   └── ...                Phase 3+ package markers (platform_win, voice, memory)
└── tests/                 unit, security, integration/e2e placeholders
```

## Setup and run (Phase 1-2)

Prerequisites: Ollama running on port 11434 with `llama3.2:latest` installed
(primary; LM Studio on port 1234 is optional and never loaded at the same time as
Ollama's model); Python 3.12 (`py -3.12`); Git.

```powershell
# 1. Project-local virtual environment (already created in Phase 1)
py -3.12 -m venv .venv

# 2. Install SUNDAY in editable mode with dev tools (project-local only)
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

# 3. Optional environment file (defaults work without it)
Copy-Item .env.example .env

# 4. Checks (offline/mock; live Ollama tests are opt-in and excluded by default)
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests
.\.venv\Scripts\python.exe -m ruff format --check src tests
```

Run the desktop app (text chat; default provider `ollama`, read-only health check):

```powershell
.\.venv\Scripts\python.exe -m sunday
```

The window starts in **Chat** mode. Switch to **Agent Preview** to use the Phase 2
agent pipeline: deterministic commands ("Open Calculator", "Check battery",
"Set volume to 40", "Calculator kholo", "बैटरी कितनी है?") run without any model
call; other action requests go through the structured planner. Every tool is
simulated and the UI shows `SIMULATION ONLY`; consequential simulated actions
(e.g. deleting a virtual file, shutdown) require approval in a trusted dialog
(Deny is the default). Nothing real is opened, changed or executed.

Opt-in live Ollama smoke test (3 synthetic prompts: English, Hindi, Hinglish; TTFT/total,
cold/warm, provider peak RSS and free RAM). Run only when **no other heavy local model is
loaded** (e.g. pause OpenCode and unload LM Studio's model first). The script never unloads,
loads or reconfigures any inference service and refuses to run if LM Studio has a loaded model:

```powershell
.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py
# optional evidence file:
.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py --out docs\phase1_live_smoke.json

# Phase 2 live planner evaluation (simulated tools only; never approves consequential actions):
.\.venv\Scripts\python.exe scripts\phase2_live_planner_smoke.py --out docs\phase2_live_planner_results.json

# Phase 2.1 live evaluation (121-case dataset; full/planner-only/end-to-end; checkpoint/resume):
.\.venv\Scripts\python.exe scripts\phase2_1_live_evaluation.py --mode full --out docs\phase2_1_live_results.json
# offline M10 performance probe (no model calls):
.\.venv\Scripts\python.exe scripts\phase2_1_performance_probe.py --out docs\phase2_1_performance.json

# Phase 2.2 live evaluation (consistent per-case metrics; same safety guards):
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --mode full --dataset docs\phase2_2_final_holdout_dataset.json --out docs\phase2_2_holdout_rerun.json
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --mode full --dataset docs\phase2_1_eval_dataset.json --out docs\phase2_2_live_results.json
```

Phase 1 live evidence was recorded by the user in `docs/phase1_live_smoke.json`
(EN/HI/Hinglish ok, cold TTFT 6.71 s, warm 0.536 s / 0.403 s, provider peak 2887 MB,
minimum free RAM 6.65 GB). Phase 2 live planner results are in
`docs/phase2_live_planner_results.json` / `docs/PHASE_2_EVALUATION.md`.

`SUNDAY_PROVIDER=mock` is test-only and clearly labelled in the UI. `SUNDAY_PROVIDER=lmstudio`
(or `SUNDAY_LMSTUDIO_ENABLED=true` when no provider is set) selects the optional LM Studio
adapter; it is never the default and never falls back to another provider. Cloud AI, remote
access and non-loopback hosts are rejected.

Phase 2.3 adds bidirectional plan validation (a plan must cover every requested action and every
step must be justified by the request), one bounded semantic repair, and a guard that never
guesses a missing volume/brightness value. The final status is CONDITIONAL: the 121-case set
passes every gate, but the independent 90-case set is below the planner accuracy targets. See
`docs/PHASE_2_3_FINAL_REPORT.md`.

Ollama / LM Studio checks (read-only):

```powershell
Invoke-RestMethod http://127.0.0.1:11434/api/tags
Invoke-RestMethod http://127.0.0.1:1234/v1/models
```

Phase 0 / 0.1 validation probes and benchmark (optional, stdlib only):

```powershell
python scripts/phase0_lm_probe.py
python scripts/phase0_behaviour_probe.py
python scripts/phase0_1_bench.py --provider ollama --out docs/phase0_1_ollama_bench.json
```

Dependency installation is done phase by phase with the user's approval; see
`docs/DECISIONS.md` section 6.

## Safety summary

- **Allow automatically:** open approved apps, public browser searches, read
  permitted files, system information, supported volume/brightness changes.
- **Require confirmation:** delete/move files, shutdown/restart, submit forms,
  send messages, install software, modify system settings, send personal data
  online.
- **Block always:** credential extraction, private data disclosure, arbitrary
  shell, elevation, security bypass, unrestricted destructive operations.
- Emergency stop, no hidden persistence or monitoring, separate Brave profile,
  untrusted web/document content, no success without verification.

## Limitations found so far

- Ollama is CPU-only here: ~8 tok/s decode, ~0.16 s warm first token, ~8 s cold
  load (measured at ctx 4096). Short structured calls take 2-9 s.
- RAM is tight on 16 GB: keep one heavy model loaded; LM Studio at 32768 context
  x 4 slots left only 0.69 GB free; use context <= 8192 with `--parallel 1`.
- Ollama `llama3.2:latest` has weak native tool-calling discipline (emitted an
  out-of-range volume and unnecessary tool calls in benchmarks). SUNDAY uses
  strict JSON-schema plans, deterministic fast paths and an external validator +
  safety engine; native tool calls are never trusted.
- LM Studio rejects `json_object` response format; strict `json_schema` works.
- No Hindi Windows TTS voice installed; no built-in "Hey Sunday" wake-word model.
- Cloud AI pricing/free tiers (Gemini, Groq) and Tailscale plan limits are
  UNKNOWN - verify official docs before enabling anything.
- The original development blueprint was not present; `docs/BLUEPRINT.md` is
  reconstructed from the Phase 0 brief with a Phase 0.1 amendment.
- **Phase 1 limitations:** in-RAM history only; the LM Studio adapter was deferred in Phase 1
  (it is implemented as an optional provider in Phase 2.2). Live Ollama evidence exists
  (`docs/phase1_live_smoke.json`); the
  test-harness caveat below remains.
- **Phase 2 limitations:** every tool is simulated (no real Windows/browser/file/power
  action); approvals are in-memory and single-use; the semantic validator is deterministic
  and conservative, not a proof of intent; live planner accuracy
  is an engineering indicator, not a safety proof for real control.
- **Phase 2 test-harness caveat (carried from Phase 1):** pytest runs with `--capture=no` (set in `pyproject.toml`)
  because Tcl/Tk root creation on Windows intermittently failed under pytest output capture.
  `caplog` still captures logs; see `docs/PHASE_1_PROGRESS.md` M5 caveats.
