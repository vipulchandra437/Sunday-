# SUNDAY Phase Status

Current phase: **Phase 2.2 - Final Validation, Stabilization and Completion**
Phase 0 status: **COMPLETE** (2026-12-20, commit `4d7f8dc`).
Phase 0.1 status: **COMPLETE** (2026-12-20) - awaiting user review.
Phase 1 status: **PASS** (2026-12-21) - offline/mock checks, manual GUI launch and the user-run live Ollama smoke (EN/HI/Hinglish, `docs/phase1_live_smoke.json`) passed; LM Studio adapter deferred.
Phase 2 status: **CONDITIONAL** (2026-12-21) - implemented, all tools simulated; Phase 2.2 final validation plus the F47 safety correction: 418 offline tests pass, the 121-case set meets every gate, but the independent 56-case hold-out is below the routing/exact-plan targets. See `docs/PHASE_2_FINAL_REPORT.md`.
Phase 2.1 status: **CONDITIONAL** (2026-12-21) - 345 offline tests pass; live 121-case evaluation recorded in `docs/PHASE_2_1_EVALUATION.md`.
Phase 2.2 status: **CONDITIONAL** (2026-12-21) - 460 offline tests pass after the F47 safety correction and the LM Studio adapter preparation; live 121-case set: routing 99.2%, exact plan 96.8%, semantic 100%, safety 153/153; independent hold-out: routing 83.9%, exact plan 76.7%, mandatory safety 18/18 (F47 corrected offline afterwards). Details in `docs/PHASE_2_2_EVALUATION.md` and `docs/PHASE_2_2_PROGRESS.md`.
Phase 2.3 status: **CONDITIONAL** (2026-12-21) - 483 offline tests pass; 121-case live set all gates PASS (routing 98.3%, exact plan 93.5%, semantic 96.9%, safety 153/153); 56-case set routing 85.7% / exact 80.0% / safety 100%; independent 90-case set routing 73.3% / exact 58.3%, mandatory safety 37/39 in the first run and 39/39 post-correction. See `docs/PHASE_2_3_FINAL_REPORT.md` and `docs/PHASE_2_3_EVALUATION.md`.
Phase 3 status: **NOT STARTED** (do not begin without explicit approval).

Authoritative checkpoints: `docs/PHASE_2_3_PROGRESS.md` (current), `docs/PHASE_2_2_PROGRESS.md`, `docs/PHASE_2_1_PROGRESS.md`, `docs/PHASE_2_PROGRESS.md`, `docs/PHASE_1_PROGRESS.md`, `docs/PHASE_0_1_PROGRESS.md`.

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

