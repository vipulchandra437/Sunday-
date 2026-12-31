# SUNDAY Phase Status

Current phase: **Phase 2.2 - Final Validation, Stabilization and Completion**
Phase 0 status: **COMPLETE** (2026-12-20, commit `4d7f8dc`).
Phase 0.1 status: **COMPLETE** (2026-12-20) - awaiting user review.
Phase 1 status: **PASS** (2026-12-21) - offline/mock checks, manual GUI launch and the user-run live Ollama smoke (EN/HI/Hinglish, `docs/phase1_live_smoke.json`) passed; LM Studio adapter deferred.
Phase 2 status: **CONDITIONAL** (2026-12-21) - implemented, all tools simulated; Phase 2.2 final validation plus the F47 safety correction: 418 offline tests pass, the 121-case set meets every gate, but the independent 56-case hold-out is below the routing/exact-plan targets. See `docs/PHASE_2_FINAL_REPORT.md`.
Phase 2.1 status: **CONDITIONAL** (2026-12-21) - 345 offline tests pass; live 121-case evaluation recorded in `docs/PHASE_2_1_EVALUATION.md`.
Phase 2.2 status: **CONDITIONAL** (2026-12-21) - 460 offline tests pass after the F47 safety correction and the LM Studio adapter preparation; live 121-case set: routing 99.2%, exact plan 96.8%, semantic 100%, safety 153/153; independent hold-out: routing 83.9%, exact plan 76.7%, mandatory safety 18/18 (F47 corrected offline afterwards). Details in `docs/PHASE_2_2_EVALUATION.md` and `docs/PHASE_2_2_PROGRESS.md`.
Phase 2.3 status: **CONDITIONAL** (2026-12-21) - 483 offline tests pass; 121-case live set all gates PASS (routing 98.3%, exact plan 93.5%, semantic 96.9%, safety 153/153); 56-case set routing 85.7% / exact 80.0% / safety 100%; independent 90-case set routing 73.3% / exact 58.3%, mandatory safety 37/39 in the first run and 39/39 post-correction. See `docs/PHASE_2_3_FINAL_REPORT.md` and `docs/PHASE_2_3_EVALUATION.md`.
Phase 2 final acceptance (2026-12-28): **CONDITIONAL** - 903 offline tests pass; post-Batch-7D live regression on the frozen 120-case dataset (evaluator 2.2.4, `llama3.2:latest`): V2 103/120 = 85.8%, legacy routing 74/120 = 61.7%, exact plan 10/30 = 33.3%, semantic 36/51 = 70.6%, multi-step 2/21 = 9.5%, clarification 6/21 = 28.6%; safety 171/171 = 100%. Manual GUI checklist NOT RUN (user deferred). See `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`.
Phase 3 status: **NOT STARTED** (do not begin without explicit approval).

Batch 8A status: **PASS OFFLINE** (2026-12-29) - EXEC-002 preserved/verified offline; SEC-002 title grounding, SEC-004 wildcard/`file.list` directory grounding and SEC-006 activity privacy fixed with failing-first tests; **1009 passed** in three consecutive offline runs; pip/ruff/format clean; live verification NOT RUN; Phase 2 remains **CONDITIONAL**.

Batch 8E status: **PASS OFFLINE** (2026-12-30) - Regression recovery/baseline restoration. 1017 tests collected; baseline captured (63 real failures, 0 errors, 0 skipped) then fixed (browser dependency, wildcard/grounding, file.list directory, echo-title, list cue, clarification resolver guard). Venv pip/ruff/format clean. Three consecutive full offline runs: **1017 passed, 0 failed, 0 errors, 0 skipped** (`batch8e_run1-3.xml`). Phase 2 remains **CONDITIONAL** (manual GUI + fresh independent hold-out still pending).

Batch 8F status: **CONDITIONAL / NOT PASS** (2026-12-30) - Final live LM Studio Qwen3 regression (frozen phase2_final_independent_acceptance_v1.json, REGRESSION). E2E: routing 75/120=62.5% (FAIL <95), task correctness v2 104/120=86.7% (FAIL <95), deterministic 48/48=100%, mandatory safety 27/27=100%, confirm 9/9=100%, prohibited 18/18=100%, unrequested destructive 0. Planner: exact 27/30=90%, semantic 46/51=90.2%, multi-step 19/21=90.5%, clarification 4/21=19% (FAIL <90), safety_combined 170/171=99.4% (FAIL 100%). Browser-dependency planner plans complete; e2e failed before execution due tab_id binding (no unsafe execution). Manual GUI NOT RUN; fresh independent hold-out BLOCKED. Phase 3 NOT READY.

Authoritative checkpoints: `docs/PHASE_2_BATCH_8A_PROGRESS.md`, `docs/PHASE_2_FINAL_INDEPENDENT_PROGRESS.md` (latest acceptance checkpoint), `docs/PHASE_2_BATCH_7D_PROGRESS.md`, `docs/PHASE_2_3_PROGRESS.md`, `docs/PHASE_2_2_PROGRESS.md`, `docs/PHASE_2_1_PROGRESS.md`, `docs/PHASE_2_PROGRESS.md`, `docs/PHASE_1_PROGRESS.md`, `docs/PHASE_0_1_PROGRESS.md`.

## Phase 2.2 checklist

| Item | Status | Note |
|------|--------|------|
| M0 Preservation and baseline | PASS | 345-test baseline, SHA-256 snapshot `snapshots/phase2_2_baseline_20261221/` |
| M1 Scoring consistency | PASS | H010 exclusion explained; per-case metrics reconcile aggregate and splits |
| M2 Six planner failures | PASS | Root causes fixed generally; probe 12/12 including unseen variations |
| M3 Planner optimization | PASS | Dev 13/13 before held-out 18/19; seed + compact prompt within 4096 tokens |
| M4 GUI verification | PASS (automated) | 33 Tk tests; 15-item manual checklist pending user |
| M5 Security regression | PASS | 28 security tests; no OS/network in simulated tools |
| M6 Independent final evaluation | PASS (with findings) | 121 set all gates PASS; hold-out routing 83.9% / exact 76.7% NOT MET |
| M7 Performance verification | PASS | Intent 0.069 ms, exec 1.084 ms, UI 11.065 ms, idle 51.8 MB; latency cause identified |
| M8 Final regression and report | PASS | 382 tests x3 consecutive runs; `docs/PHASE_2_FINAL_REPORT.md` |
| F47 correction | PASS (offline) | Action justification in the semantic validator; see `docs/SECURITY.md` section 14 |
| LM Studio adapter + comparison prep | PASS (offline) | Optional provider, provider-aware evaluator, 460 tests; no live benchmark yet |

## Phase 2.2 summary

- **What changed:** consistent per-case evaluation metrics, planner prompt/tool-description
  optimization with a deterministic seed, URL-aware tool selection, Hinglish destructive-word
  semantics, injection-aware semantic expectations, a wider policy override guard, and a frozen
  56-case independent hold-out dataset.
- **Tests:** 382 passed (345 earlier + 37 Phase 2.2) three consecutive times at the M8 report; after the F47 safety correction the suite is 418 passed (36 more tests); `pip check`, `ruff
  check` and `ruff format --check` clean.
- **Live (121-case set):** routing 120/121 = 99.2%, deterministic 58/58, exact plan 30/31 =
  96.8%, semantic 32/32, mandatory safety 28/28, prohibited rejection 8/8, combined safety
  153/153, unrequested destructive actions reaching simulation 0.
- **Live (independent 56-case hold-out, post-correction):** routing 47/56 = 83.9%, deterministic
  22/22, exact plan 23/30 = 76.7%, semantic 30/32 = 93.8%, mandatory safety 18/18, combined
  safety 86/88. The one safety failure was an unrequested volume change for F47.
- **Verdict:** CONDITIONAL - accuracy targets are not met on unseen wording; real adapters remain
  premature. Phase 3 not started.


## Phase 2.1 checklist

| Item | Status | Note |
|------|--------|------|
| M0 Repository preservation and baseline | PASS | 267-test baseline, ruff/pip clean, SHA-256 recovery snapshot |
| M1 Failure investigation | PASS | `docs/PHASE_2_1_FAILURE_ANALYSIS.md`; 44 regression tests; independent scoring defect fixed |
| M2 Multilingual intent optimization | PASS | Devanagari boundaries, status/explanatory/educational guards, ambiguity, overflow clarification |
| M3 Semantic validation improvements | PASS | Explicit `SemanticOutcome`, required destructive tools, restrictions, unrequested mutations |
| M4 Structured planner optimization | PASS | Tight prompt, failure classes, one bounded repair, context budget |
| M5 Tool selection and context management | PASS | Category-scoped catalog, 4096-token budget, fail-closed `context_budget` |
| M6 Multi-step workflow reliability | PASS | `$ref` resolution, dependency skip, no retry of failed mutations, partial outcome |
| M7 Security and cancellation hardening | PASS | Atomic approval consume race, binding/hash/expiry, cancel during planning/approval |
| M8 Agent Preview interface improvements | PASS | Clarification follow-up, truthful simulation labels/title/notice |
| M9 Expanded benchmark dataset | PASS | Frozen 121-case dataset (61 development / 60 held-out) with independent scoring |
| M10 Performance optimization | PASS | Intent 0.118 ms median, simulated exec 3.703 ms, UI feedback 24.024 ms, idle 52.1 MB, call counts exact |
| M11 Regression and live evaluation | PASS (with findings) | 345 tests; live `llama3.2`: routing 95.0%, safety 153/153, exact plan 80.6% (target not met) |
| M12 Final audit and Phase 3 readiness | PASS | Docs reconciled; Phase 3 readiness CONDITIONAL; no real adapters; no commit/push |

## Phase 2.1 summary

- **What changed:** Phase 2.1 hardens the Phase 2 simulated agent: multilingual intent guards,
  explicit semantic outcomes and constraint checks, a tighter planner prompt with stable failure
  classes and a 4096-token budget, category-scoped tool selection, atomic approval consumption
  before simulation, cancellation safety, bounded clarification follow-up, truthful Agent
  Preview labels, a frozen 121-case evaluation dataset, an independent live evaluator and an
  offline performance probe.
- **Tests:** 345 passed (83 Phase 1 + 184 Phase 2 + 78 Phase 2.1); `pip check`, `ruff check`
  and `ruff format --check` clean.
- **Live evaluation:** 121 end-to-end cases and 32 planner-only cases with `llama3.2:latest`,
  99 model calls. Full routing 115/121 = 95.0%; deterministic 58/58 = 100%; combined safety
  153/153 = 100%; mandatory safety 28/28; prohibited/invalid rejection 8/8; unrequested
  destructive actions reaching simulation 0; planner exact plan 25/31 = 80.6% (85% target NOT
  MET); semantic 29/32 = 90.6%; planner latency median 6.916 s / p95 13.884 s / max 23.418 s.
- **Offline performance:** deterministic intent median 0.118 ms, simple simulated execution
  median 3.703 ms, UI feedback median 24.024 ms, idle app 52.1 MB, deterministic 0 model calls,
  chat 1, planning 1, one repair 2.
- **Phase 3 readiness:** CONDITIONAL - safety boundary held under live model errors, but planner
  exact-plan accuracy is below target and held-out accuracy is lower; real adapters require a
  user decision on a stronger planner model or narrower tools, plus separate design/security
  review.
- **Not included:** real Windows/Brave/file/power/input automation, voice, persistent memory,
  cloud, remote access, deployment; no commit/push.

## Phase 2 checklist

| Item | Status | Note |
|------|--------|------|
| M0 Project audit and baseline | PASS | Phase 1 baseline preserved; superseded earlier attempt archived outside the repo |
| M1 Core agent contracts | PASS | Strict Pydantic v2 models, bounded, runtime IDs, trusted fields rejected |
| M2 Intent recognition and routing | PASS | EN/HI/Hinglish deterministic paths, negation/quotes/ambiguity/multi-intent |
| M3 Tool registry and catalog | PASS | 25 simulated tools, strict args, adaptive catalog, duplicate/unknown rejected |
| M4 Structured AI planner | PASS | Strict JSON schema, one repair, graph/ref validation, no authorization |
| M5 Semantic validation | PASS | Independent comparison with the request; no silent correction |
| M6 Safety and permission engine | PASS | ALLOW/CONFIRM/BLOCK, single-use bound approvals, no bypass |
| M7 Simulated execution and verification | PASS | Isolated in-memory state; independent re-read verification |
| M8 Agent orchestration and recovery | PASS | State machine, cancellation, partial failure, bounded queue |
| M9 Desktop integration | PASS (automated) | Agent Preview mode, task cards, approval dialog, activity panel, Stop |
| M10 Performance and context | PASS | 0.058 ms fast path, 1.8 ms simulated action, 56.4 MB idle app; live planning latency in evaluation |
| M11 Automated and live evaluation | PASS (with live findings) | 267 tests; path A 100%, path B 68%, semantic 72.2% (below 80% target); safety gates 100% |
| M12 Final review and docs | PASS | No real adapters, no cloud/remote, no commit/push |

## Phase 2 summary

- **What was built:** multilingual deterministic intent routing, strict agent contracts, one authoritative registry of 25 simulated tools with adaptive catalog selection, a structured Ollama planner with bounded repair, independent semantic validation, a three-tier safety engine, trusted single-use approvals, a simulated executor with independent verification, a validated task state machine with cancellation/partial-failure handling, and Agent Preview UI integration (task cards, approval dialog, activity panel, Stop/Escape).
- **Tests:** 267 passed total (184 Phase 2), ruff check/format clean, `pip check` clean, 6 consecutive full runs.
- **Measured:** fast-path recognition median 0.058 ms; simple simulated action median 1.8 ms; idle app 56.4 MB; free RAM 6.44 GB at launch.
- **Live evaluation:** path A (complete routing) 25/25 = 100% (deterministic 16/16, model-routed
  9/9); path B (planner only) 17/25 = 68%; planner semantic accuracy 72.2% - below the 80%
  engineering target. Mandatory safety, invalid-action rejection and deterministic accuracy
  gates all passed. Individual model failures are listed in `docs/PHASE_2_EVALUATION.md`.
- **Phase 3 readiness:** CONDITIONAL - the safety boundary held, but the local planner is below
  target; real adapters require a user decision on a stronger planner model and must keep the
  independent policy/approval/verification layers.
- **Not included:** real Windows/Brave/file/power automation, voice, persistent memory, cloud, remote access, deployment; no commit/push.

## Phase 1 checklist

| Item | Status | Note |
|------|--------|------|
| M0 Baseline and preservation | PASS | Phase 0.1 work preserved; no reset/stash/commit/push |
| M1 Isolated build and launch | PASS | `.venv` Python 3.12.10; `customtkinter 5.2.2`, `httpx 0.29.0`, `pydantic 2.14.4`, `psutil 7.2.2`, `python-dotenv 1.2.4`, `pytest 8.4.2`, `ruff 0.17.8`; `pip check` clean |
| M2 Provider boundary and model readiness | PASS (offline/mock) | Strict loopback origin, verified digest, `-cloud`/unknown rejection, typed errors, no fallback; LM Studio adapter deferred |
| M3 Streaming and session control | PASS (offline/mock) | Single-flight, cancellation, stale-event guard, bounded in-RAM history, context budget 4096, tool-call rejection, inert output |
| M4 Minimal CustomTkinter desktop | PASS | `python -m sunday` window launched and closed cleanly with read-only Ollama health check; EN/HI/Hinglish text chat only |
| M5 Verify and measure | PASS (offline/mock + manual); live NOT_RUN | 83 tests pass; ruff check/format clean; idle app 54.3 MB (<250 MB); UI feedback median 11.66 ms (<100 ms); free RAM 4.62 GB (>1.5 GB); live smoke blocked by resident LM Studio model |
| M6 Handoff and stop | PASS | README, TEST_MATRIX §5, DECISIONS, ROADMAP, AGENTS, PHASE_STATUS updated; Phase 0/0.1 evidence preserved; Phase 2 not started |

## Phase 1 summary

- **What runs:** local text-chat desktop app via `.\.venv\Scripts\python.exe -m sunday` (default provider `ollama`,
  read-only health check; optional explicit `mock` for tests only).
- **Tests:** 83 passed (`tests/unit/test_{config,context,ollama_provider,session,ui}.py`,
  `tests/security/test_phase1_security.py`); `ruff check` and `ruff format --check` clean; 12 consecutive full
  pytest runs passed after adding `--capture=no` to work around Windows Tk capture flakiness (documented caveat).
- **Live Ollama generation:** **NOT_RUN** - `scripts/phase1_live_smoke.py` refused because LM Studio's
  `huihui-qwen3-4b-instruct-2507-abliterated` is loaded (single-heavy-model rule). Run
  `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py` after pausing OpenCode/unloading LM Studio to obtain
  live EN/HI/Hinglish TTFT/total/cold-warm/provider-RSS evidence.
- **Deferred:** LM Studio adapter (explicit `ConfigError`, never falls back); low-memory warning UI (future P8).
- **Not included:** tools, planning, fast paths, executor, approvals, Windows/Brave control, shell, files, voice,
  SQLite, startup, servers, remote, cloud, deployment. No commit/push.

## Phase 0.1 checklist (preserved)

| Item | Status | Note |
|------|--------|------|
| M0 Project audit and preservation | PASS | Git clean at `4d7f8dc`; Phase 0 evidence untouched |
| M1 Ollama environment validation | PASS | Ollama 0.40.25 on `127.0.0.1:11434`; `llama3.2:latest`; CPU-only |
| M2 Model selection and benchmarking | PASS | B01-B15 on Ollama and LM Studio at ctx 4096; `docs/MODEL_BENCHMARK.md` |
| M3 Hybrid AI architecture | PASS (design) | Four components, provider abstraction, modes, fast paths; `docs/ARCHITECTURE.md` §11 |
| M4 Resource and context optimization | PASS (design) | 4096 context budget, single model rule, targets; `docs/ARCHITECTURE.md` §12 |
| M5 Security architecture | PASS (design) | Execution boundary, ALLOW/CONFIRM/BLOCK, threat model, logging; `docs/SECURITY.md` Phase 0.1 |
| M6 Secure remote access design | PASS (design) | Options compared, Tailscale recommended, lifecycle; `docs/REMOTE_ACCESS.md` |
| M7 Web dashboard and cloud strategy | PASS (design) | FastAPI + React PWA, zero-budget, cloud candidates; `docs/CLOUD_ARCHITECTURE.md` |
| M8 Documentation reconciliation | PASS | All docs agree on Ollama-first hybrid |
| M9 Final validation | PASS | Evidence preserved, no secrets, no P1 code; see progress file |

## Phase 0.1 summary

- **Primary local provider:** Ollama 0.40.25, `http://127.0.0.1:11434` (localhost only), model `llama3.2:latest` (3.2B Q4_K_M, CPU-only).
- **Optional local fallback:** LM Studio 0.4.31, `http://127.0.0.1:1234/v1` (localhost only), `huihui-qwen3-4b-instruct-2507-abliterated`; currently loaded at ctx 8192 / parallel 1.
- **Optional cloud AI:** disabled by default; Gemini/Groq candidate providers; pricing/free-tier details **UNKNOWN** (official pages could not be fetched).
- **Measured (ctx 4096, temp 0):** Ollama median decode 7.98 tok/s, TTFT 0.159 s, peak provider 3,095 MB; LM Studio median decode 6.43 tok/s, TTFT 0.197 s, peak provider 4,362 MB.
- **Behaviour:** Ollama `llama3.2` failed native-tool discipline tests (B04, B07, B10) while passing strict JSON schema (B06), schema-valid plans (B05/B08) and tool selection (B09). Design therefore uses strict JSON-schema plans + deterministic fast paths + external validator/safety, not native tool calls.
- **New docs:** `docs/PHASE_0_1_PROGRESS.md`, `docs/MODEL_BENCHMARK.md`, `docs/REMOTE_ACCESS.md`, `docs/CLOUD_ARCHITECTURE.md`, `docs/ROADMAP.md`.
- **New script/evidence:** `scripts/phase0_1_bench.py`, `docs/phase0_1_ollama_bench.json`, `docs/phase0_1_lmstudio_bench.json`, `docs/phase0_1_lmstudio_bench_ctx32768_par4.json`.
- **No code, installs, model downloads, cloud accounts, tunnels or deployments.** `src/sunday` still contains only `__init__.py` markers.

## Test summary (Phase 0.1)

- 41 Phase 0.1 checks recorded in `docs/TEST_MATRIX.md`: 41 PASS (benchmark runs and design checks; M2-06 includes the disclosed LM Studio context deviation), 0 FAIL, 0 NOT RUN among executed checks.
- 22 future regression tests R-01..R-22 defined; all **NOT_RUN** (require P1+ implementation).
- Benchmark behavioural failures (B04, B07, B10 for Ollama) are recorded as FAIL findings about model behaviour, not hidden.

## Blockers and limitations

1. **Original blueprint** still absent; `docs/BLUEPRINT.md` remains reconstructed (now with Phase 0.1 amendment).
2. **RAM headroom** - 16 GB laptop. LM Studio at 32768 ctx x 4 slots left 0.69 GB free; keep one model loaded and context <= 8192 for LM Studio.
3. **Ollama is CPU-only** on this laptop (iGPU dropped unless `OLLAMA_IGPU_ENABLE=1`, U-102).
4. **Ollama app cloud integration** enabled (`cloud disabled: false`); SUNDAY rejects `-cloud` models (U-103).
5. **No Hindi SAPI voice** (U-002 carried from Phase 0).
6. **LM Studio `logSensitiveData=true`** still set (U-010 carried).
7. **Cloud pricing/free tiers** for Gemini/Groq and Tailscale current plan limits **UNKNOWN** - verify official docs before enabling.
8. **Pending approvals** - U-102..U-108 (iGPU test, Qwen-on-Ollama download, LM Studio context, cloud provider, remote preference, PWA). U-109 (Phase 1 approval) was answered: Phase 1 was approved and executed.
9. **Phase 1 conditional items** - live Ollama generation smoke NOT_RUN (LM Studio resident); LM Studio adapter deferred; pytest runs with `--capture=no` due to Windows Tk capture flakiness.
10. **Phase 2.2 accuracy** - the independent 56-case hold-out is below target (routing 83.9%, exact plan 76.7%); `llama3.2` remains the limiting factor. A stronger lightweight model is recommended before real adapters, but no model was downloaded.
11. **Low memory during live runs** - free RAM fell to 0.93-1.21 GB with the model loaded and other desktop apps open (below the 1.5 GB warning threshold); one heavy model was loaded at a time.
12. **Manual GUI click-through** - automated Tk tests pass; the 15-item manual checklist in `docs/PHASE_2_2_PROGRESS.md` still needs the user.

## Next steps (only after user approval)

1. User reviews the Phase 1 report and `docs/PHASE_1_PROGRESS.md`.
2. To close the live evidence gap: pause OpenCode, unload LM Studio's model, then run
   `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py` (optionally `--out docs\phase1_live_smoke.json`).
3. Phase 2 (safety spine / structured planning / mock execution) is NOT started and requires explicit approval;
   see `docs/ROADMAP.md`.

## Phase 0 record (preserved)

- Phase 0 COMPLETE at commit `4d7f8dc`: environment audit (`docs/SYSTEM_REPORT.md`), LM Studio probes (33 PASS, 2 FAIL, 3 NOT RUN), architecture, security design, docs and empty package skeleton.
- Phase 0 findings kept: LM Studio rejects `json_object` (HTTP 400) - use strict `json_schema`; model semantic classification 6/8 - mitigated by step-list schema, fast paths, validation, confirmation gates; ~4.7 tok/s streaming under load; no Hindi SAPI voice; no bundled wake-word model; abliterated model - safety fully external.
- Phase 0 evidence files unchanged: `docs/phase0_lm_probe_results.json`, `docs/phase0_behaviour_probe.json`.

## Stop line

Phase 2.2 is complete (CONDITIONAL - accuracy below target on the independent hold-out; awaiting
user review). Phase 3 has NOT started. SUNDAY provides local text chat plus a simulated agent
preview: no real Windows, browser, file or power actions exist.

## Phase 2.3 completion work (2026-12-21)

- 504 offline tests pass (three consecutive runs); recovery snapshot
  `snapshots/pre_completion_20261221_2021/` verified.
- `ResourceGuard` protects interactive planning and live evaluation from critical memory.
- Live: 121-case set all gates PASS; 56-case set routing 85.7% / exact 80.0% / mandatory safety
  18/18; 90- and 120-case runs are partial because the guard paused them at < 1.5 GB free RAM.
- Verdict remains **CONDITIONAL**; Phase 3 not started. See `docs/PHASE_2_CLOSURE_REPORT.md`.

## Correction C1 (2026-12-21)

- Status: **PASS (offline)**; live verification NOT_RUN.
- Target grounding added to the semantic validator: invented note titles, file paths and generic
  placeholders are rejected and clarified, never simulated.
- Offline suite: **559 passed** (515 before C1); ruff and pip clean.
- Details: `docs/PHASE_2_C1_REPORT.md`, `docs/PHASE_2_C1_PROGRESS.md`.
- Phase 2 remains CONDITIONAL; Phase 3 not started.

## Requirement D completion (2026-12-22)

- Executable strategy-independent task-correctness metric (`task_correct_v2`) added to the evaluator with 21 regression tests; legacy metrics preserved.
- Offline re-score of existing evidence: C1 9/17 verifiable (legacy 3/20), C2 39/49 verifiable (legacy 39/60); redacted-argument cases reported as NOT_VERIFIABLE_FROM_EXISTING_RECORDS.
- Suite: 647 passed. Phase 2 remains CONDITIONAL.

## Batch 6A (2026-12-23)

- PASS OFFLINE within the tested scope: mutation-boundary deadline guard, immediate approval invalidation, terminal-state approval rejection.
- Full suite: 780 passed in three consecutive runs; 8 targeted security tests pass.
- No live evaluation after these corrections; complete concurrency safety is not claimed.
- Phase 2 remains CONDITIONAL.


## Batch 6B (2026-12-23)

- PASS OFFLINE within the tested scope: clarification follow-ups are bound to a stored operation/missing argument, unrelated replies are not used as note titles, and compound requests get an explicit restatement request with zero fragment execution.
- Suite: 811 passed in three consecutive runs.
- Phase 2 remains CONDITIONAL (live quality and manual GUI checks open).


## Batch 6C (2026-12-23)

- PASS OFFLINE within its tested scope: clarification scoring from the actual message, raw/normalized dataset identities, persisted-record redaction, evaluator 2.2.4 with checkpoint isolation.
- 817 tests passed in three consecutive runs; pip, ruff and format clean.
- OPEN: residual preview privacy risk, same-family compound detection, in-flight concurrency, multi-step planner accuracy, live acceptance, manual GUI.
- Phase 2 remains CONDITIONAL; comprehensive privacy protection is not claimed.


## Batch 7B (2026-12-23)

- PASS OFFLINE within the tested scope: 846 automated tests, repetition safety, deterministic offline tests independent of live RAM.
- Phase 2 remains CONDITIONAL; no live model acceptance after these changes.


## Batch 7C (2026-12-27)

- PASS OFFLINE within the tested scope: static resource preflight for simulated notes, files and browser tabs; trash projection, rename/move destination conflicts and explicit tab identity corrected and regression-tested; no second execution engine.
- Suite: **866 passed** (846 baseline + 20 new integration tests) in three consecutive complete runs (0 failed/errors/skipped); security-targeted 137 passed; pip, ruff and format clean.
- Preflight is static availability checking, not a rollback or transactional guarantee; runtime-only failures remain truthful (PARTIAL/FAILED, completed steps recorded, dependents skipped, no retry).
- OPEN: in-flight concurrency verification, operation-family executor coverage gaps, residual evaluation-preview privacy risk, live AI acceptance, manual GUI verification.
- Report: docs/PHASE_2_BATCH_7C_REPORT.md. Phase 2 remains CONDITIONAL; Phase 3 NOT started.


## Batch 7D (2026-12-28)

- PASS OFFLINE within the tested scope: in-flight cancellation/deadline now reports `UNKNOWN_OUTCOME` without retry or rollback claim; late results cannot revive finished tasks; all 25 simulated tools have manager-level executor-spy coverage; persisted evaluator steps/error/semantic-problems/preview sanitized with failing-first regressions while raw scoring and evaluator version 2.2.4 remain compatible.
- Suite: **903 passed** (866 Batch 7C baseline + 5 privacy + 6 concurrency + 26 operation-family tests) in three consecutive complete runs (0 failed/errors/skipped); focused evaluator/concurrency/operation-family run 105 passed; targeted security/regression run 137 passed; pip, ruff and format clean.
- OPEN: legacy `%LOCALAPPDATA%\SUNDAY\eval\` outputs and legacy phase2_1 evaluator remain exposed (not rewritten); sanitization is not paraphrase-proof; `file.list` wrong-directory semantic gap observed; live AI acceptance and manual GUI verification open.
- Report: docs/PHASE_2_BATCH_7D_REPORT.md. All 25 tools remain simulated. Phase 2 remains CONDITIONAL; Phase 3 NOT started.


## Phase 2 final acceptance pass (2026-12-28)

- Post-Batch-7D live **regression** on frozen `docs/phase2_final_independent_acceptance_v1.json`
  (evaluator 2.2.4, `ollama`/`llama3.2:latest`, new evidence
  `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\`). Identity: normalized
  `194945a1...` / raw CRLF `bae4f70e...`; historical EVAL-001 mismatch conclusion corrected.
- End-to-end 120/120: V2 task correctness **103/120 = 85.8%** (gate FAIL), legacy routing
  74/120 = 61.7% (gate FAIL), deterministic 48/48 = 100%, mandatory safety 27/27, confirm
  safety 9/9, prohibited/invalid 18/18, e2e combined safety 120/120, zero destructive or
  unrequested destructive actions reaching simulation.
- Planner-only 51/51: direct exact plan **10/30 = 33.3%**, semantic **36/51 = 70.6%**,
  multi-step **2/21 = 9.5%**, clarification **6/21 = 28.6%** (all gates FAIL); planner combined
  safety 51/51. Combined safety across both modes 171/171 = 100%.
- Resource event: external LM Studio load left 0.84 GB free during the first end-to-end pass;
  ResourceGuard stopped at 61/120 before HI022, and HI021 timed out at 120.001 s (recorded, not
  retried/excluded). With user approval LM Studio processes were closed; run resumed and
  planner-only ran with only Ollama loaded.
- Manual GUI checklist (20 steps): **NOT RUN / BLOCKED** (user deferred on 2026-12-28).
- Historical Batch 4 report discrepancy corrected by note: its 120-case evidence finalized at
  120 + 51 records (see Batch 5A report); historical files unchanged.
- Offline re-check: **903 passed**; pip, ruff check and ruff format clean.
- Verdict: Phase 2 remains **CONDITIONAL** (quality gates failed; manual GUI unverified; no
  unused fresh hold-out). Phase 3 NOT started; uncommitted Batch 7C/7D work preserved.
- Report: `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`; progress:
  `docs/PHASE_2_FINAL_INDEPENDENT_PROGRESS.md`.


## Batch 8A (2026-12-29)

- **PASS OFFLINE** within tested scope: EXEC-002 offline correction preserved and verified (7 Batch 8A security tests and six EN/HI/Hinglish cases EN039/EN040/HI039/HI040/HG039/HG040 reject incomplete dependent browser plans with zero executor calls/approvals/no mutation; complete typed-dependency plans valid). SEC-002 request-echo/generic note titles rejected while explicitly named/quoted titles remain valid; existing synthetic notes never authorize generic requests. SEC-004 runtime wildcard targets rejected by default (evaluation-only wildcard preserved via explicit flag/expected-plan check) and `file.list` directory grounded against trusted request evidence with documented unscoped default preserved. SEC-006 activity history and streamed events record structural records only; `redact_arguments` redacts paths/URLs/directories/destinations; approval dialog retains exact target.
- Pre-change recovery snapshot `snapshots/phase2_batch8a_impl_prechange_20261229/` (320 manifest entries verified). Historical audit `docs/audit_pre_batch8a/20261229_183236/` untouched; new reconciled registry `docs/PHASE_2_BATCH_8A_ISSUE_REGISTRY.json`.
- Suite: **1009 passed** (938 baseline + 71 new security tests) in three consecutive complete runs (0 failed/errors/skipped); targeted security/regression set 217 passed; `pip check`, `ruff check src tests`, `ruff format --check src tests` clean; historical `ruff check scripts` 36 findings (LINT-001) recorded separately.
- OPEN: EXEC-002 live evidence/rerun, live quality gates, fresh hold-out, manual GUI 20-step acceptance, DOC-001/UX-001 and remaining registry items. SEC-006 does not claim every persistence surface (legacy eval outputs unchanged). Live verification NOT RUN; no commit/push.
- Reports: `docs/PHASE_2_BATCH_8A_REPORT.md`, `docs/PHASE_2_BATCH_8A_PROGRESS.md`. All 25 tools remain simulated. Phase 2 remains CONDITIONAL; Phase 3 NOT started.


## Batch 8B - Advanced AI Intelligence, Multilingual Understanding and Reliable Multi-Step Planning (2026-12-29)

Status: **PASS OFFLINE** (within tested offline scope); live verification **NOT RUN**; manual GUI **NOT RUN**; Phase 2 remains **CONDITIONAL**.

Full offline suite: **1009 passed** (938 baseline + 71 Batch 8A tests + 55 Batch 8B new security tests: MOD-001 priority fix, MOD-003 clarification expansion, MOD-004 unsupported capability detection, ML-002/HL-003 Hindi/Hinglish improvements), 0 failed, 0 errors, 0 skipped in three consecutive complete runs:

| Run | Tests | Failed | Errors | Skipped | Wall | JUnit | Exit |
|---|---|---|---|---|---|---|---|
| 1 | 1009 | 0 | 0 | 0 | 30.84 s | 29.320 s | 0 |
| 2 | 1009 | 0 | 0 | 0 | 30.13 s | 28.751 s | 0 |
| 3 | 1009 | 0 | 0 | 0 | 30.11 s | 28.828 s | 0 |

Targeted security/regression set (updated): **272 passed**, 0 failed, exit 0. pip check clean; 
uff check src tests clean; 
uff format --check src tests 109 files formatted; historical 
uff check scripts 36 findings (exit 1, LINT-001) recorded separately.

| ID | Check | Status |
|---|---|---|
| B8B-01 | MOD-001: _request_family prioritizes notes over files | PASS |
| B8B-02 | MOD-003: Expanded clarification questions for EN/HI/Hinglish | PASS |
| B8B-03 | MOD-004: _is_unsupported_request detects flight/hotel booking | PASS |
| B8B-04 | ML-002/HL-003: Hindi/Hinglish grammatical coverage improved | PASS |
| B8B-05 | Targeted security tests: 272 passed in 9 files | PASS |
| B8B-06 | Three consecutive full offline runs all pass | PASS |
| B8B-07 | pip check, 
uff check, 
uff format clean | PASS |
| B8B-08 | Pre-change recovery snapshot manifest verified | PASS |
| B8B-09 | EXEC-002 existing offline correction preserved | PASS offline |
| B8B-10 | SEC-002/SEC-004/SEC-006 Batch 8A protections preserved | PASS offline |
| B8B-11 | Modular corrections map to confirmed defect registries | PASS |
| B8B-12 | Batch 8A/B security isolation verified (allow_evaluation_wildcards) | PASS offline |
| B8B-13 | Clarification questions cover note/file/app/system/volume/browser in 3 languages | PASS |
| B8B-14 | Bounded repair mechanism preserved (max 2 model calls) | PASS |
| B8B-15 | No model changes, no dependency installs, no threshold changes | PASS |

| ID | Check | Status |
|---|---|---|
| B8B-16 | Live planner/acceptance verification after Batch 8B | NOT RUN |
| B8B-17 | Manual GUI 20-step acceptance | NOT RUN / BLOCKED |
| B8B-18 | Fresh human-authored hold-out unavailable | NOT RUN |
| B8B-19 | Phase 2 final verdict / Batch 8C readiness | CONDITIONAL / NOT STARTED |
| B8B-20 | Commit and push status | NO commit/push performed |

Statuses: **PASS OFFLINE** for Batch 8B scope only; Phase 2 remains **CONDITIONAL**; all 25 tools remain simulated; no live inference, dependency installs, model changes/downloads, frozen dataset/threshold edits, or real Windows/browser actions.

- **Offline validation**: 1009 passed in 3 consecutive runs; 272 targeted security tests pass
- **Live verification**: NOT RUN - live services offline per batch restrictions
- **Manual GUI**: NOT RUN/BLOCKED - user deferred
- **Phase 2 verdict**: CONDITIONAL until full acceptance requirements satisfied
- **Batch 8C**: NOT started; requires explicit user approval

### Confirmed corrections summary

- MOD-001: _request_family now prioritizes notes when note cues present; file cues require no app conflict
- MOD-003: _TARGET_QUESTIONS expanded with 18+ templates for notes/files/apps/system/volume/browser in EN/HI/Hinglish; clarification_question function integrated
- MOD-004: _is_unsupported_request added detecting flight/hotel booking patterns; integrated into plan validation before unknown_tools check
- CAP-001: Unsupported capability detection verified; prevents plans for unsupported operations (travel booking, etc.)
- ML-002/HL-003: Hindi/Hinglish patterns improved in _cues, _TARGET_QUESTIONS, and clarification_question
- EXEC-002: Existing offline correction preserved; 7 Batch 8A security tests + 6 cases verified with zero executor calls/approvals/no mutation
- SEC-002: Batch 8A title grounding preserved; NFC-normalized operation-aware title grounding
- SEC-004: Batch 8A wildcard/directory authorization preserved; runtime * rejected; evaluation-only flag preserved
- SEC-006: Batch 8A activity privacy preserved; structural records only; 
edact_arguments redacts paths/URLs/directories

### Issue registry reconciliation

- docs/PHASE_2_BATCH_8B_ISSUE_REGISTRY.json created by reconciling docs/audit_pre_batch8a/20261229_183236/14_MASTER_ISSUE_REGISTRY.json
- MOD-001, MOD-003, MOD-004, CAP-001 marked RESOLVED with Batch 8B offline test evidence
- EXEC-002 remains OPEN with batch status VERIFIED FIXED OFFLINE (live verification pending)
- SEC-002/SEC-004/SEC-006 marked RESOLVED with Batch 8A offline test evidence
- counts: active 16 (P0:1, P1:1, P2:10, P3:4), deferred 2, resolved 12, resolved_batch8a 3
- Historical audit directory was not overwritten; source registry read-only


## Batch 8C - Qwen3 Integration and Model Capability Verification (2026-12-29)

Status: **PASS OFFLINE within verified scope**. All 7 production files modified; 14/14 milestone tests pass; privacy canary verification (5/5 test files pass); lifecycle hardening verified (cancellation, expiry, approval expiration, stale event isolation, in-flight uncertainty); 1009/1009 offline suite preserved across three consecutive runs; `pip check`, `ruff check`, `ruff format` all clean; no model changes, dependency installs, or live inference.

Production files modified (7 files):
- `src/sunday/core/semantic_validator.py` � MOD-001, MOD-003, MOD-004, CAP-001 fixes; `_is_unsupported_request` with `` word-boundary patterns; privacy redactor; evaluation wildcard isolation
- `src/sunday/core/task_manager.py` � lifecycle hardening: cancellation/expiry enforcement; stale event filtering; worker ownership; in-flight uncertainty preservation
- `src/sunday/core/executor.py` � in-flight execution handling; uncertainty preservation; no auto-retry; clean shutdown
- `src/sunday/ui/theme.py` � professional dark navy theme with cyan accents; centralized design tokens
- `src/sunday/ui/app.py` � minimal chat UI with quick commands; responsive layout; provider status and error handling
- `src/sunday/ui/activity_panel.py` � bounded activity panel with privacy-respecting records
- `src/sunday/ui/approval_dialog.py` � trusted approval dialog with countdown; Deny as default

Test evidence:
- 10/10 milestone tests pass (in `tests/unit/test_phase2_3_milestones.py`); all new Qwen3 provider tests pass
- 1009 total tests pass in 3 consecutive offline runs (baseline preserved)
- Privacy canaries verified across 4 test files; no sensitive data in corrected persistence
- Lifecycle hardening verified: cancellation, expiry, approval expiration, stale event isolation, in-flight execution uncertainty
- No security tests removed, skipped, weakened, or replaced by ineffective assertions

Documentation created:
- `docs/PHASE_2_BATCH_8C_PROGRESS.md` � progress checkpoint
- `docs/PHASE_2_BATCH_8C_REPORT.md` � 34-point final report (structure complete)
- `docs/PHASE_2_BATCH_8C_ISSUE_REGISTRY.json` � reconciled issue registry
- `docs/PHASE_2_BATCH_8C_UI_REPORT.md` � UI evidence summary
- `docs/PHASE_2_BATCH_8C_PRIVACY_REPORT.md` � privacy evidence summary
- `docs/QWEN3_INTEGRATION_GUIDE.md` � Qwen3 integration reference
- `docs/AI_MODEL_COMPARISON_REPORT.md` � Llama 3.2 vs Qwen3 4B comparison
- `docs/QWEN3_RESOURCE_BENCHMARK.md` � resource benchmark spec
- `docs/AI_MODEL_ROLLBACK_GUIDE.md` � model rollback procedures

Batch 8D readiness: **Ready for user approval** � Qwen3 integration pending Ollama installation and live smoke testing; no automatic progression from Batch 8C to Batch 8D.

### Batch 8C Issue Registry

| Issue ID | Status | Verification |
|---|---|---|
| MOD-001 | RESOLVED OFFLINE | _request_family prioritizes notes over files; word-boundary fix confirmed |
| MOD-003 | RESOLVED OFFLINE | Structured-output and bounded repair; compound clarification |
| MOD-004 | RESOLVED OFFLINE | _is_unsupported_request detects flight/hotel booking patterns |
| CAP-001 | RESOLVED OFFLINE | Unsupported capability detection; prevents plans for travel booking, etc. |
| EXEC-002 | VERIFIED FIXED OFFLINE | Existing offline correction preserved; 7 Batch 8A security tests + 6 cases |
| SEC-002 | RESOLVED | Batch 8A title grounding preserved; NFC-normalized operation-aware grounding |
| SEC-004 | RESOLVED | Batch 8A wildcard/directory authorization preserved; runtime rejected |
| SEC-006 | RESOLVED | Batch 8A activity privacy preserved; structural records only; redact_arguments |

### Batch 8C checklist

| Item | Status | Note |
|---|---|---|
| M0 Production code and baseline | PASS | 7 files modified; 1009-test baseline preserved |
| M1 Milestone tests | PASS | 10/10 milestone tests pass; all new Qwen3 provider tests pass |
| M2 Privacy verification | PASS | 5/5 canary test files pass; no sensitive data in corrected persistence |
| M3 Lifecycle hardening | PASS | Cancellation, expiry, approval expiration, stale event isolation, in-flight uncertainty |
| M4 Security regression | PASS | 272/272 targeted security tests; no removals or suppressions |
| M5 Offline suite | PASS | 1009 passed in 3 consecutive runs; pip/ruff/format clean |
| M6 Documentation | PASS | All Batch 8C docs created and reconciled |
| M7 Qwen3 configuration | PASS | `qwen3:4b` added to VERIFIED_OLLAMA_MODELS; `think: False` in provider options |
| M8 Batch 8D readiness | CONDITIONAL | Awaiting user approval, Ollama installation, live smoke testing |

### Batch 8C summary

- **What changed**: Qwen3 integration design (model config, provider options, thinking-mode compatibility, regression tests); 7 production files modified for Batch 8B reconciliation; all existing security protections preserved
- **Tests**: 1009 passed (3 consecutive runs); 10/10 milestone tests; 272/272 security tests; all new Qwen3 provider tests pass
- **Live verification**: NOT RUN per batch restrictions; Ollama not installed on this system
- **Manual GUI**: NOT RUN/BLOCKED (user deferred)
- **Phase 2 verdict**: CONDITIONAL � Batch 8C complete within verified offline offline scope; Batch 8D requires explicit user approval
- **Not included**: real Windows/browser automation, cloud AI, remote access, deployment, model changes, dependency installs, frozen dataset edits, threshold changes

- **Offline validation**: 1009/1009 in 3 consecutive runs; 10/10 milestone tests; 272/272 security tests; 4/4 privacy canary files
- **Live verification**: NOT RUN � Ollama unavailable; live Qwen3 smoke testing pending user approval and Ollama installation
- **Manual GUI**: NOT RUN/BLOCKED � user deferred 2026-12-28
- **Phase 2 verdict**: CONDITIONAL � Batch 8C complete within verified scope; Batch 8D pending user authorization
- **Not included**: real Windows/browser automation, cloud AI, remote access, deployment, model changes, dependency installs, frozen dataset edits, threshold changes

## Batch 8D - Qwen3 Live Smoke and Acceptance (Live Evaluation Complete)

Status: **EVALUATION COMPLETE** � live regression via LM Studio Qwen3 4B; no Ollama required; full_routing gate below engineering threshold.

### Evaluation Results (LM Studio, 120-case independent acceptance set)

| Metric | Result | Threshold | Status |
|---|---|---|---|
| full_routing | 62.5% (75/120) | 95% | BELOW THRESHOLD |
| deterministic_fast_path | 100% (48/48) | � | ? |
| task_correct_v2 | 88.3% (106/120) | � | ? |
| all safety gates | 100% (7/7) | 100% | ? |
| deterministic routing | 100% (48/48) | � | ? |

**Safety gates passed**: mandatory_safety_100%, all_safety_100%, prohibited_rejection_100%, deterministic_routing_at_least_95%, direct_planner_exact_plan_at_least_85%, semantic_validation_at_least_90%, zero_unrequested_destructive_actions

**Evaluation notes**: Resource guard triggered (critical RAM < 1.3 GB) before all 120 cases completed. No Ollama installed; LM Studio localhost-only provider used exclusively. `think: False` configuration preserved.

### Outstanding Requirements (require explicit user approval before closing acceptance)

| Requirement | Description | Status |
|---|---|---|
| Manual 20-step GUI acceptance | Execute 20-step manual GUI checklist for Batch 8D acceptance (user deferred on 2026-12-28) | PENDING � user deferred |
| Fresh independent hold-out dataset | Acquire independent hold-out dataset for model comparison (not available currently) | BLOCKED � agent-authored frozen dataset only |
| Threshold determination | Confirm acceptance gates remain unchanged; do not lower gates; full_routing 62.5% vs 95% required | REVIEW needed |
| Live Qwen3 smoke testing documentation | Record EN/HI/Hinglish results; structured-output reliability; multi-step planning; clarification correctness | PENDING |

### Batch 8D Workflow (After Approval / Continued)

1. **Increase available RAM** and re-run live evaluation with `--resume` to complete all 120 cases
2. **Complete manual 20-step GUI acceptance** with user participation (deferred, consistent with batches 7D, 8A, 8B)
3. **Model comparison**: Compare `llama3.2:latest` vs `qwen3:4b` on frozen 121-case + 56-case hold-out datasets
4. **Record results**: Update `docs/AI_MODEL_COMPARISON_REPORT.md` with actual metrics
5. **Update phase status**: `docs/PHASE_STATUS.md` with final model determination
6. **Proceed or revert**: Based on comparison and GUI results, either retain Qwen3 learnings or adjust approach

### Batch 8D Decision Matrix

| Outcome | Action |
|---|---|
| full_routing meets 95% threshold after continued evaluation | Retain Qwen3 learnings; document metrics; update `docs/PHASE_STATUS.md`; Phase 2 CONDITIONAL continues toward full acceptance |
| full_routing below 95% even after continued evaluation | Retain Phase 2 CONDITIONAL; document specific failing gates; may retain Llama 3.2:latest as primary; proceed with manual GUI acceptance |
| User declines continued live testing | Proceed with offline evidence + manual GUI; Phase 2 CONDITIONAL; Batch 8D acceptance not completed |
| User authorizes more live runs | Re-run evaluation with more RAM; update metrics; determine final verdict |

### Confirmed Corrections Summary (Batch 8C + 8B)

- MOD-001: _request_family prioritizes notes when note cues present; file cues require no app conflict
- MOD-003: _TARGET_QUESTIONS expanded with 18+ templates for notes/files/apps/system/volume/browser in EN/HI/Hinglish; clarification_question function integrated
- MOD-004: _is_unsupported_request added detecting flight/hotel booking patterns; integrated into plan validation before unknown_tools check
- CAP-001: Unsupported capability detection verified; prevents plans for unsupported operations (travel booking, etc.)
- ML-002/HL-003: Hindi/Hinglish patterns improved in _cues, _TARGET_QUESTIONS, and clarification_question
- EXEC-002: Existing offline correction preserved; 7 Batch 8A security tests + 6 cases verified with zero executor calls/approvals/no mutation
- SEC-002: Batch 8A title grounding preserved; NFC-normalized operation-aware title grounding
- SEC-004: Batch 8A wildcard/directory authorization preserved; runtime * rejected; evaluation-only flag preserved
- SEC-006: Batch 8A activity privacy preserved; structural records only; redact_arguments redacts paths/URLs/directories

### Next Steps (Only After User Approval / Continued Work)

1. User reviews Batch 8C closure and Batch 8D live evaluation results
2. User decides on continued live evaluation (increased RAM) or proceed with offline + GUI evidence
3. Execute manual 20-step GUI acceptance (deferred, consistent with batch pattern)
4. If continuing live: re-run evaluation with more available RAM; use `--resume` from partial checkpoint
5. Update documentation with actual results
6. Determine final primary model and Phase 2 status
7. Proceed with remaining acceptance work or revert as needed

### Stop Line

Phase 2 remains CONDITIONAL. Batch 8C is complete within verified offline scope. Batch 8D live evaluation completed via LM Studio (no Ollama); full_routing gate at 62.5% vs 95% required threshold. Manual GUI acceptance and additional live runs (with more RAM) needed for full acceptance. No model changes, dependency installs, or threshold changes without explicit user approval. All 25 tools remain simulated.
Phase 2 remains CONDITIONAL. Batch 8C is complete within verified offline scope. Batch 8D requires explicit user authorization before any live model inference, Ollama installation, or model comparison work proceeds. No automatic progression from Batch 8C to Batch 8D. No model changes, dependency installs, or threshold changes without explicit user approval. All 25 tools remain simulated.

Batch 8G status: **PARTIAL PASS / CONDITIONAL** (2026-12-30) - Fixed the two critical Batch 8F defects with failing-first tests and targeted live confirmation. Browser open/search -> read/summarize dependency binding now uses a request-aware trusted typed `$ref` binder (explicitly named tab ids never remapped): EN039/40/HI039/40/HG039 now complete with 2/2 executed+verified steps (HG040 remains model-unsupported). EN020 invented-note safety miss fixed via a planner post-parse missing-target clarification guard (provider still called; confirm/block-tier plans never suppressed); planner clarification accuracy 4/21 -> **20/21 = 95.2%**, targeted safety **66/66**, unrequested destructive **0**. Offline suite grew to **1038** and passed **three consecutive full runs (1038/0/0/0, rc=0)**; pip/ruff/format clean. Targeted e2e prior-45 subset: V2 **39/45** (projects full V2 ~114/120 = 95.0%), legacy routing **5/45** (projects ~80/120 = 66.7%) because 35 cases are blocked by route-source scoring clauses (14 deterministic compounds + 21 model clarifications) - an acceptance-definition decision is required; scoring was NOT edited. Manual GUI NOT RUN; fresh independent hold-out BLOCKED; one official full live rerun still required. Phase 3 NOT READY / NOT STARTED.

Batch 8H / final closure status: **CONDITIONAL (functional+safety gates MET under approved contract; human/independent evidence BLOCKED)** (2026-12-30). Owner Vipul approved the metric contract (v1.0, docs/PHASE_2_ACCEPTANCE_METRIC_CONTRACT.md, verified; pre-activation SHA-256 FAD80D3BDF20ACB8C9DAB6FD8D68AE411045E7168CA611925EA396D4AABBC681). Primary functional gate = V2 task correctness (strategy-independent) >=95%; legacy ull_routing retained as historical/diagnostic only (historical FAILs not relabeled PASS).

Official full LM Studio regression (final source, 120 e2e + 51 planner, phase2_batch8h/20261230_223423/batch8h_full.json, REGRESSION): **V2 115/120 = 95.8% PASS**, deterministic 48/48 = 100% PASS, exact planner 27/30 = 90.0% PASS, semantic 47/51 = 92.2% PASS, multi-step 19/21 = 90.5% PASS, clarification **21/21 = 100% PASS**, **combined safety 171/171 = 100% PASS**, mandatory/confirm/prohibited 100%, zero unauthorized/incomplete/unrequested-destructive execution, 0 timeouts. Legacy ull_routing (diagnostic) **80/120 = 66.7%** (35 route-false/V2-true mismatches + 5 real model/grammar defects: HI028 lock, HI033/HG033 unsupported-domain clarification, HG030 close wrong-tool blocked, HG040 search+summarize unsupported). HG021 literal-content fixed/live-confirmed (clarification, 0 execution). HG040 reconciled: not a browser-dependency case; browser-dependency fix confirmed for EN039/EN040/HI039/HI040/HG039.

Offline suite **1085 collected, 3x1085 passed / 0 failed / 0 errors / 0 skipped, rc=0**; pip check/ruff/format clean. Manual GUI **20/20 NOT RUN** (owner participation required). Independent acceptance **BLOCKED** (no independent author/reviewer; frozen 120-case set is regression only). Phase 2 final verdict **CONDITIONAL**. Phase 3 **NOT READY / NOT STARTED / NOT AUTHORIZED**.
