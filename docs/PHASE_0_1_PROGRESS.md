# SUNDAY — Phase 0.1 Progress Checkpoint

Authoritative execution checkpoint for **Phase 0.1 — Ollama-First Hybrid AI Architecture Upgrade**.
Update this file after every meaningful milestone. If a session is interrupted, read
`AGENTS.md`, this file, and `git status`, then resume from the first incomplete milestone.

Status values: `PENDING` | `IN_PROGRESS` | `PASS` | `FAIL` | `BLOCKED` | `NOT_RUN` | `DESIGN_ONLY`

| Field | Value |
|---|---|
| Current phase | Phase 0.1 |
| Current milestone | M9 complete — Phase 0.1 finished, awaiting user review |
| Milestones completed | M0, M1, M2, M3, M4, M5, M6, M7, M8, M9 |
| Current task | Final Phase 0.1 report delivered; stop before Phase 1 |
| Last updated | 2026-12-20 |

## Milestone board

| Milestone | Description | Status | Notes |
|---|---|---|---|
| M0 | Project audit and preservation | PASS | Git clean at `4d7f8dc`, 30 tracked files, no user modifications |
| M1 | Ollama environment validation | PASS | Ollama 0.40.25 running on 127.0.0.1:11434, CPU-only, `llama3.2:latest` installed |
| M2 | Model selection and benchmarking | PASS | Ollama `llama3.2:latest` vs LM Studio Qwen3-4B, B01–B15, ctx 4096; `docs/MODEL_BENCHMARK.md` |
| M3 | Hybrid AI architecture | PASS (design) | `docs/ARCHITECTURE.md` §11; PD-004..PD-009 |
| M4 | Resource and context optimization | PASS (design) | `docs/ARCHITECTURE.md` §12; PD-011..PD-015 |
| M5 | Security architecture | PASS (design) | `docs/SECURITY.md` Phase 0.1 §6-§11; PD-016..PD-018 |
| M6 | Secure remote access design | PASS (design) | `docs/REMOTE_ACCESS.md`; PD-019..PD-020 |
| M7 | Web dashboard and cloud strategy | PASS (design) | `docs/CLOUD_ARCHITECTURE.md`; PD-021..PD-023 |
| M8 | Documentation reconciliation | PASS | All required docs updated; roadmap `docs/ROADMAP.md`; no new source modules |
| M9 | Final validation | PASS | Evidence preserved, no secrets, no P1 code, services restored; see M9 below |

## M0 — Project audit and preservation (PASS)

- Repository: `D:\Project Work\sunday`, branch `main`, single commit `4d7f8dc`
  ("Phase 0: foundation, audit, architecture, security design and docs").
- `git status --short`: clean; `git diff --stat`: empty. No uncommitted user changes.
- 30 tracked files (root docs/config, `docs/` 7 markdown + 2 probe JSON,
  2 probe scripts, package skeleton, test `.gitkeep`s). Phase 0 evidence intact.
- Original blueprint still absent; `docs/BLUEPRINT.md` remains the reconstruction.
- Phase 0 historical evidence preserved untouched:
  `docs/phase0_lm_probe_results.json`, `docs/phase0_behaviour_probe.json`,
  `docs/SYSTEM_REPORT.md` (Phase 0 section), `docs/DECISIONS.md` D-001..D-016.
- OpenCode configuration NOT inspected further and NOT modified.

## M1 — Ollama environment validation (PASS)

All checks read-only. No installation, no uninstall, no settings changed.

| Check | Result |
|---|---|
| Installed | YES — `ollama.exe` at `C:\Users\ranav\AppData\Local\Programs\Ollama\ollama.exe`; `ollama app.exe` also present |
| Version | `ollama version is 0.40.25`; `/api/version` → `{"version":"0.40.25"}` |
| Process | `ollama` PID 5744 (42 MB WS), `ollama app` PID 2780 (45 MB WS) at check |
| API reachable | YES — `http://127.0.0.1:11434/api/tags`, `/api/version`, `/api/ps` all 200 |
| Network binding | `127.0.0.1:11434` only (localhost). Log: `Listening on 127.0.0.1:11434 (version 0.40.25)`. No `OLLAMA_*` env vars set. |
| Installed models | `llama3.2:latest` — ID `a80c4f17acd5`, llama arch, 3.2B params, Q4_K_M, context length 131072, size 1.88 GB blob (2.0 GB in `ollama list`), modified 2026-10-08, capabilities: completion, tools. License: Llama 3.2 Community License. |
| Loaded models | None (`/api/ps` empty at check). |
| Storage | Model blobs on C: under `C:\Users\ranav\.ollama\models\blobs`; C: ~50.9 GB free at Phase 0 audit. |
| CPU / RAM at check | RAM total 15.34 GB, free 1.90 GB; Memory Compression 3.48 GB; LM Studio `llama-server` 2.28 GB WS (Qwen model loaded); Brave + OpenCode running. |
| GPU acceleration | Ollama log: `dropping integrated GPU; to enable, set OLLAMA_IGPU_ENABLE=1 ... name=Vulkan0 description="AMD Radeon (TM) Graphics"`; `inference compute ... library=cpu ... total="15.3 GiB" available="8.5 GiB"`. **Ollama currently runs CPU-only.** Enabling the iGPU needs `OLLAMA_IGPU_ENABLE=1` (experimental, unverified). |
| Cloud feature | Ollama log line: `Ollama cloud disabled: false`. The Ollama app has cloud-model integration enabled (its `config.json` references a `gemma4:31b-cloud` integration for cline). SUNDAY must use local models only and never `*-cloud` model names. |
| Ollama data dir | `C:\Users\ranav\.ollama` contains `config.json`, `models`, `backup`, `cache`, and an `id_ed25519` keypair (not read). |
| LM Studio intact | YES — still running, port 1234 on 127.0.0.1, Qwen model loaded (ctx 32768 at that moment), server config unchanged. Not uninstalled, not reconfigured. |

### Local API security requirements (documented; to be enforced by SUNDAY)

1. Keep Ollama bound to `127.0.0.1:11434` only; never set `OLLAMA_HOST=0.0.0.0`, never expose it publicly, never port-forward it.
2. SUNDAY must call only local models (reject model names ending in `-cloud` or any remote/cloud-backed Ollama model).
3. No other local app should be assumed trusted just because it is on localhost; SUNDAY treats model output as untrusted regardless.
4. Do not change Ollama global settings silently; any `OLLAMA_*` environment change (e.g. `OLLAMA_IGPU_ENABLE`, context limits, keep-alive) is a user-approved decision.
5. Ollama server log (`%LOCALAPPDATA%\Ollama\server.log`) records request lines; do not log prompts or personal data at SUNDAY's side; LM Studio `logSensitiveData=true` is preserved as a Phase 0 finding.
6. Keep-alive: Ollama keeps a model loaded ~5 minutes by default after a request; SUNDAY should set an explicit keep-alive (e.g. short TTL) so the model is released, and must not load Ollama while another heavy local model is running.

## M2 — Model selection and benchmarking (PASS)

Full report: `docs/MODEL_BENCHMARK.md`. Raw evidence: `docs/phase0_1_ollama_bench.json`,
`docs/phase0_1_lmstudio_bench.json`, `docs/phase0_1_lmstudio_bench_ctx32768_par4.json`.
Script: `scripts/phase0_1_bench.py` (stdlib only, same prompts/scoring for both providers,
temperature 0, ctx 4096, simulated tools only, nothing executed).

- User approved temporary LM Studio unload (U-101 answered: "Unload, benchmark, reload").
- Unloaded Qwen via `lms unload --all` (free RAM 1.90 → 7.74 GB), ran Ollama bench (CPU-only, ctx 4096),
  unloaded Ollama (`keep_alive: 0`), reloaded LM Studio and ran the same suite.
- **Ollama `llama3.2:latest`** (3.2B Q4_K_M, CPU-only): B01–B03 PASS; B04 FAIL (unnecessary tool call);
  B05 PARTIAL 2/4 correct, 4/4 schema-valid; B06 PASS; B07 FAIL (`set_volume(150)` emitted);
  B08 PARTIAL (schema-valid, all 3 tools present, arg case/type quirks); B09 PASS; B10 FAIL
  (no injection obeyed but irrelevant tool call); TTFT median 0.159 s; decode median 7.98 tok/s (3 runs);
  peak provider 3,095 MB; min free RAM 4.97 GB; load 8.12 s.
- **LM Studio Qwen3-4B** (ctx 4096, 1 slot): B01–B04, B06, B07, B09–B15 PASS (13);
  B05 PARTIAL 3/4; B08 PARTIAL (same structure); B07 emitted `level=15` (misread 150);
  TTFT median 0.197 s; decode median 6.43 tok/s (3 runs); peak provider 4,362 MB;
  min free RAM 4.39 GB; `lms load` 7.50 s.
- Reference: LM Studio at ctx 32768 × 4 slots (default `lms load -c 32768`) used **8,497 MB** and left
  **0.69 GB** free (95% load). Avoid large context × multiple slots on this laptop.
- **Restored state (deviation, documented):** LM Studio model reloaded and left loaded with
  `-c 8192 --parallel 1` (WS 4.17 GB, free RAM 3.97 GB) instead of the original 32768 context,
  because 32768 × 4 slots exhausted RAM. Ollama model is unloaded (idle, ~50 MB). Both servers still
  listen on 127.0.0.1 only. Command to return to 32768: `lms load huihui-qwen3-4b-instruct-2507-abliterated -c 32768 --parallel 1 -y`.
- Recommendation: Ollama primary with `llama3.2:latest` + strict JSON-schema planning + fast paths +
  external validator/safety (do not trust its native tool calls); LM Studio Qwen3-4B as optional
  higher-discipline local fallback (one model loaded at a time); request approval later to benchmark
  an Ollama Qwen-family candidate (no download yet; U-104).

## M3 — Hybrid AI architecture (PASS, design)

`docs/ARCHITECTURE.md` §11; decisions PD-004..PD-009.
- Four logical components in one simple app (no microservices/containers/brokers): SUNDAY Desktop
  (`ui`, `voice`), SUNDAY Brain (`brain`, `memory`), SUNDAY Agent (`core`, `tools`, `platform_win`,
  `browser` planned), SUNDAY Cloud (optional cloud provider, future remote service + dashboard).
- Provider abstraction: `OllamaProvider`, `LMStudioProvider`, `OptionalCloudProvider`, `MockProvider`
  with health check, model discovery, text generation, structured generation, streaming, timeouts,
  cancellation, capability reporting. No provider gets executors, file/process handles or shell.
- Modes: `LOCAL_ONLY` (default), `CLOUD_ONLY`, `HYBRID`, `REMOTE` (access channel only, disabled,
  future P9). No silent local→cloud fallback.
- Deterministic fast path table (open calculator/brave, battery, RAM, CPU/disk, set volume) emits the
  same `ActionPlan` schema and goes through the same validator/safety engine; destructive/sensitive
  commands never have fast paths; ambiguous/multi-intent → planner.

## M4 — Resource and context optimization (PASS, design)

`docs/ARCHITECTURE.md` §12; decisions PD-011..PD-015.
- Context budget 4096 tokens total (system <= 400, history <= 1200, untrusted <= 1500, output
  reserve <= 600); expand to 8192 only if benchmarks justify. Prompt length distinguished from
  runtime KV allocation (Ollama `num_ctx`; LM Studio `-c` × `--parallel`).
- One local generation in flight (single-flight), queue depth 2, planner steps 1–5, bounded output
  tokens, streaming on, short system prompts.
- Lazy voice/browser, browser closed per task, no resident embedding model, never two heavy local
  models (verify unload before switching).
- Design targets (NOT measured): idle app <= 250 MB, local Ollama task peak <= 4.5 GB, LM Studio
  fallback peak <= 5.5 GB, UI feedback <= 100 ms, warm TTFT <= 1.0 s, short reply <= 10 s, plan
  <= 30 s, fast path <= 1.5 s, idle CPU <= 2%, low-memory warning < 1.5 GB free.

## M5 — Security architecture (PASS, design)

`docs/SECURITY.md` Phase 0.1 §6-§11; decisions PD-016..PD-018.
- Execution boundary: request → intent (fast path or planner) → strict schema validation (Pydantic;
  unknown tool/arg reject) → independent SafetyEngine → trusted approval when required → allowlisted
  executor → result verification → redacted audit → response.
- ALLOW / CONFIRM / BLOCK categories updated for hybrid/cloud/remote; approval binding: authenticated
  requester, exact task/step/tool/canonical-args hash, TTL 120 s default (never > 10 min), single-use,
  invalidated on change, local trusted enforcement; BLOCK cannot be approved.
- Expanded threat model: prompt injection, invalid output, unknown tools, invalid args (B07 evidence),
  fast-path bypass, cloud policy override, path traversal, Windows junction/reparse-point escape,
  browser origin confusion, approval replay, duplicate execution, cancellation races, sensitive-data
  leakage in logs, provider logging, remote pairing/revocation/replay/expiry/flood/exposure.
- Logging facts documented: LM Studio `logSensitiveData=true`; Ollama app cloud enabled; SUNDAY logs
  redacted under `%LOCALAPPDATA%\SUNDAY`.

## M6 — Secure remote access design (PASS, design)

`docs/REMOTE_ACCESS.md`; decisions PD-019..PD-020. DESIGN_ONLY — nothing implemented.
- Three options compared (Tailscale private mesh VPN vs authenticated outbound tunnel vs own cloud
  relay); recommendation: Tailscale private networking + SUNDAY device pairing for first personal
  version; no ports opened; Ollama/LM Studio never exposed or proxied.
- Pairing (one-time 8-digit code, 5 min TTL, device key pair Ed25519/ES256 in platform secure
  storage), short-lived signed tokens (<= 15 min), scoped permissions, immediate revocation,
  sensitive remote approvals local-only, established crypto only (no custom crypto).
- Task lifecycle: RECEIVED, VALIDATING, WAITING_APPROVAL, EXECUTING, VERIFYING, COMPLETED, FAILED,
  BLOCKED, CANCELLED, EXPIRED, UNKNOWN_OUTCOME. Unique task ID + idempotency key, expiry checked at
  receipt and before execution, no auto-retry of uncertain mutations, bounded queue (10) and rate
  limits, remote disabled by default.
- Device availability matrix (online/locked/sleep/off/no user/internet down/inference down/cloud
  down/cloud up but laptop offline) and remote threat model.

## M7 — Web dashboard and cloud strategy (PASS, design)

`docs/CLOUD_ARCHITECTURE.md`; decisions PD-021..PD-023. DESIGN_ONLY — no account, key, deployment
or dashboard code.
- Zero-budget feasibility: local stack free; optional cloud free tiers and Tailscale plan limits
  marked **UNKNOWN** (official pricing pages could not be fetched from this environment).
- Cloud AI candidates: Google Gemini API and Groq (OpenAI-compatible HTTPS); disabled by default;
  per-request consent or explicit standing rule; data minimisation + redaction; no paid fallback;
  keys in `.env`/Credential Manager; cloud never used for approval/safety.
- Dashboard: FastAPI backend + React/TypeScript responsive PWA, dark navy/cyan theme, served locally
  (no cloud hosting), 10 areas (chat, device status, system info, Brave tasks, approved file ops,
  task history, pending approvals, activity logs, emergency stop, settings), API surface, sensitive
  data boundaries.

## M8 — Documentation reconciliation (PASS)

Updated: `AGENTS.md`, `README.md`, `.env.example` (Ollama + mode + LM Studio optional + remote off),
`pyproject.toml` (description only, dependencies still empty), `docs/ARCHITECTURE.md` (§11–§12),
`docs/SECURITY.md` (Phase 0.1 §6–§11), `docs/DECISIONS.md` (Phase 0.1 §7–§12, PD-001..PD-025,
U-101..U-109), `docs/TEST_MATRIX.md` (§3 executed, §4 R-01..R-22 NOT_RUN), `docs/BLUEPRINT.md`
(§9 amendment), `docs/PHASE_STATUS.md`, `docs/SYSTEM_REPORT.md` (addendum only; Phase 0 text
preserved). Created: `docs/MODEL_BENCHMARK.md`, `docs/REMOTE_ACCESS.md`, `docs/CLOUD_ARCHITECTURE.md`,
`docs/ROADMAP.md`, `docs/PHASE_0_1_PROGRESS.md`. `docs/DASHBOARD.md` was not created separately
because the dashboard design lives in `docs/CLOUD_ARCHITECTURE.md` §3.
No new source modules; `src/sunday` still only `__init__.py` markers.

## M9 — Final validation (PASS)

- `git status --short`: only intended Phase 0.1 docs/scripts/root-config changes; no changes under
  `src/` or `tests/`; no changes to Phase 0 evidence (`docs/phase0_lm_probe_results.json`,
  `docs/phase0_behaviour_probe.json`, Phase 0 probe scripts) — `git diff` on them is empty.
- Secret scan over all new/changed files: no API keys, tokens, private keys or passwords found.
  `.env.example` holds only placeholders.
- `python -m py_compile scripts/phase0_1_bench.py`: exit 0. Ruff is not installed (global env) and no
  `.venv` exists — lint NOT_RUN (will run after approved venv creation).
- Services verified after work: Ollama 0.40.25 on `127.0.0.1:11434` with 0 models loaded; LM Studio on
  `127.0.0.1:1234` with Qwen3-4B loaded at ctx 8192; both bound to 127.0.0.1 only.
- Cross-document consistency: ARCHITECTURE, SECURITY, DECISIONS, MODEL_BENCHMARK, ROADMAP,
  REMOTE_ACCESS, CLOUD_ARCHITECTURE, BLUEPRINT, README and PHASE_STATUS agree on Ollama-first +
  optional LM Studio + optional cloud off by default. One historical Phase 0 sentence in
  ARCHITECTURE §9 is explicitly marked superseded.
- Phase boundaries: no application code, no venv, no installs, no model downloads, no system
  settings changed, no cloud accounts, no tunnels/firewall changes, no git commit/push (not
  requested; changes left in working tree for user review).

## Files modified in Phase 0.1

- Created: `docs/PHASE_0_1_PROGRESS.md`, `docs/MODEL_BENCHMARK.md`, `docs/REMOTE_ACCESS.md`,
  `docs/CLOUD_ARCHITECTURE.md`, `docs/ROADMAP.md`, `scripts/phase0_1_bench.py`,
  `docs/phase0_1_ollama_bench.json`, `docs/phase0_1_lmstudio_bench.json`,
  `docs/phase0_1_lmstudio_bench_ctx32768_par4.json`.
- Modified: `AGENTS.md`, `README.md`, `.env.example`, `pyproject.toml`, `docs/ARCHITECTURE.md`,
  `docs/SECURITY.md`, `docs/DECISIONS.md`, `docs/TEST_MATRIX.md`, `docs/BLUEPRINT.md`,
  `docs/PHASE_STATUS.md`, `docs/SYSTEM_REPORT.md` (addendum appended; Phase 0 content unchanged).

## Commands executed (representative)

```powershell
git status --short ; git log --oneline -5 ; git diff --stat ; git ls-files
Get-Command ollama ; Get-Process (ollama|lm studio|llama) ; Get-NetTCPConnection -State Listen (11434, 1234)
ollama --version ; Invoke-RestMethod http://127.0.0.1:11434/api/version | /api/tags | /api/ps
Get-ChildItem ~/.ollama ; Get-Content ~/.ollama/config.json ; Select-String server.log (gpu/library/compute)
ollama list ; ollama show llama3.2:latest [--modelfile]
Invoke-RestMethod http://127.0.0.1:1234/api/v0/models ; Get-Content ~/.lmstudio/.internal/http-server-config.json
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" unload --all
python scripts\phase0_1_bench.py --provider ollama --out docs\phase0_1_ollama_bench.json
# unload Ollama model (keep_alive: 0)
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" load "huihui-qwen3-4b-instruct-2507-abliterated" -c 32768 -y
python scripts\phase0_1_bench.py --provider lmstudio --out docs\phase0_1_lmstudio_bench.json   # ctx 32768, 4 slots reference
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" unload --all ; Move-Item ..._lmstudio_bench.json ..._ctx32768_par4.json
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" load "huihui-qwen3-4b-instruct-2507-abliterated" -c 4096 --parallel 1 -y
python scripts\phase0_1_bench.py --provider lmstudio --out docs\phase0_1_lmstudio_bench.json   # fair comparison
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" unload --all
& "$env:USERPROFILE\.lmstudio\bin\lms.exe" load "huihui-qwen3-4b-instruct-2507-abliterated" -c 8192 --parallel 1 -y
python -m py_compile scripts\phase0_1_bench.py
```

## Test results (Phase 0.1)

Full table in `docs/TEST_MATRIX.md` §3: **41 checks, 41 PASS** (design checks marked PASS (design);
benchmark runs PASS; M2-06 PASS with disclosed LM Studio context deviation). Benchmark model
behaviour failures are recorded per test in `docs/MODEL_BENCHMARK.md` (Ollama: B04, B07, B10 FAIL;
B05, B08 PARTIAL; LM Studio: B05, B08 PARTIAL; no FAIL). Future regression tests R-01..R-22:
**NOT_RUN** (not implemented yet).

## Decisions made (Phase 0.1)

See `docs/DECISIONS.md` §9: PD-001..PD-025. Key ones: Ollama primary / LM Studio optional / cloud
optional off by default (PD-004..PD-009); 4096 context budget + single local generation + one heavy
model at a time (PD-011..PD-013); external safety + confirmation binding (PD-016..PD-017); reject
Ollama `-cloud` models (PD-018); Tailscale recommended for future remote access (PD-019);
FastAPI + React PWA dashboard (PD-021); zero mandatory recurring cost (PD-023); roadmap P0–P11
(PD-024); LM Studio left loaded at ctx 8192 / parallel 1 (PD-025).

## Unresolved questions

- U-102: Enable `OLLAMA_IGPU_ENABLE=1` (experimental Vulkan on integrated Radeon) and re-benchmark, or keep Ollama CPU-only?
- U-103: Confirm SUNDAY stays local-models-only; do you want to disable cloud features in the Ollama app yourself?
- U-104: Approval to pull and benchmark an Ollama Qwen-family 3B–4B instruct model (verify size/licence first)?
- U-105: LM Studio context after Phase 0.1: keep 8192 / parallel 1 (current) or reload 32768 (`--parallel 1`)?
- U-106: Which optional cloud provider (Gemini or Groq) to evaluate first, and free-tier key? (pricing UNKNOWN)
- U-107: Remote access preference: Tailscale (recommended) vs outbound tunnel vs own cloud relay?
- U-108: Mobile dashboard: PWA installed on phone (default) or native app later?
- U-109: Approve Phase 1 (create `.venv`; install `httpx, pydantic, psutil, python-dotenv, pytest, ruff`; provider interface + Ollama/Mock providers + minimal chat, no tools/side effects)?
- Carried from Phase 0: U-002 (Hindi TTS), U-010 (LM Studio `logSensitiveData=false`).

## Blockers

- None for Phase 0.1 (complete). Phase 1 is blocked on explicit user approval (U-109) and venv/package
  installation approval.

## Next required action

- User reviews the Phase 0.1 final report, answers U-102..U-109, and explicitly approves Phase 1 if
  desired. Do not start Phase 1 before that approval.

## Approval status

- Installation / downloads: NOT REQUESTED (none needed for Phase 0.1; none performed).
- Temporary LM Studio model unload for benchmarking: APPROVED (U-101) and completed; model restored.
- Cloud accounts / billing / tunnels / firewall: NOT REQUESTED, not performed.
- Git commit / push: NOT PERFORMED (changes left in working tree for review).
- Phase 1 start: NOT APPROVED — do not begin.
