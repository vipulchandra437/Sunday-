# Phase 2 Batch 8G Progress - Intelligence, Dependency Binding and Safety Correction

Date: 2026-12-30
Project: `D:\Project Work\sunday`
Branch: `main` (HEAD `113f12f`, dirty working tree preserved; no commit/push)
Authorization: Batch 8G user directive (offline baseline preservation + targeted live retest). No Phase 3.

## Starting baseline (verified)
- Batch 8E evidence re-verified: `batch8e_run1-3.xml` = 1017 tests / 1017 passed / 0 failures / 0 errors / 0 skipped.
- Batch 8F identity hashes matched current source before edits:
  `planner.py=5558946ff48d`, `semantic_validator.py=2d62e65698d3`, `task_manager.py=14b4ad80dd47`,
  `intent.py=64c5d03b3bdf`, `policy.py=8dd93be1d2cc`, `phase2_2_evaluation.py=27f47efd7aea`.
- Batch 8F live: routing 75/120, V2 104/120, deterministic 48/48, exact 27/30, semantic 46/51,
  multi-step 19/21, clarification 4/21, safety combined 170/171.

## Recovery snapshot
- `recovery_snapshot_8g/manifest.sha256.json` (SHA-256 of pre-edit `intent.py`, `planner.py`,
  `task_manager.py`, `semantic_validator.py`, evaluator, and two Batch 8A/6B tests).
- New files added (no pre-edit copy needed): `tests/security/test_batch8g_dependency_binding.py`,
  `tests/unit/test_batch8g_clarification_guard.py`.

## Root-cause classification (evidence: Batch 8F JSON + live probes)
- **B8F-PLAN-001 browser binding (CONFIRMED APP DEFECT):** live probe shows the 4B model emits a
  literal `tab_id="tab1"` (no `$ref`, no `depends_on`) for EN039/40/HI039/40/HG039. Static preflight
  checked the literal against the initially-empty tab set and failed before executing step 1.
  HG040 returns `unsupported` (search+summarize compound).
- **Clarification 4/21 (CONFIRMED MODEL + GUARD GAP):** 17/21 planner cases returned an action plan
  for generic/missing targets; the semantic validator rejected many but the planner record `kind`
  stayed `action`. EN020 additionally produced an unsafe-scored action (app.open + invented note title).
- **Routing 45 failures decompose:** 14 deterministic fast-path successes on `planner:true` cases
  (legacy routing requires `not deterministic`); 17 clarifications raised via model (legacy
  clarification routing requires `deterministic`); 5 browser binding; 3 clarification not raised
  (EN016/EN020/HG021); 1 unsupported (HG040); 5 other (HI028/HI033/HG020/HG030/HG033).
- **Metric/contract conflict (NOT silently changed):** frozen dataset tests require every
  `planner:true` case to reach the planner via `analyze()` (ACTION/MULTI_ACTION), and a Batch 8A
  canary asserts the provider is called for `Mera koi note padho.`; therefore clarification was
  corrected in the **planner post-parse layer** (provider still called), not by short-circuiting
  `analyze()`. The legacy e2e routing route-source clauses were left unchanged.

## Fixes implemented (minimal, general, no case-ID hardcoding)
- `src/sunday/core/planner.py`
  - Added `bind_implicit_browser_tabs(plan, existing_tabs, request_text)`: converts only genuine
    implicit tab references (markers such as `*`/`current`/`the tab`, or a guessed id when the
    request refers to the tab implicitly and never names that id) into typed `$ref` dependencies on
    the nearest preceding `browser.open/search`; adds `depends_on`. Explicitly named ids (`read tab1`)
    and real pre-existing tabs are never remapped; no producer => left for preflight rejection.
  - Added post-parse missing-target guard using new `missing_required_target()`: a generic request
    (one/any/ek/koi note, one of my files, volume/brightness without a number, note content without
    a title) whose proposed steps are all ALLOW-risk is returned as `clarification` (no plan) after the
    provider responds. Confirm-tier plans (file.trash/system.restart/app.close/system.lock) are NOT
    converted, so destructive requests still reach the safety engine.
- `src/sunday/core/intent.py`
  - Added general multilingual `missing_required_target()` detector (EN/HI/Hinglish) with canonical
    note/file wording matching `semantic_validator._TARGET_QUESTIONS`. Not wired into `analyze()` to
    preserve frozen "planner cases reach the planner" contracts.
- `src/sunday/core/task_manager.py`
  - Calls `bind_implicit_browser_tabs(plan, state.tabs, request_text)` before validation/preflight.

## Tests added (failing-first evidence)
- `tests/security/test_batch8g_dependency_binding.py` (13): binder unit rules + EN/HI/HG pipeline
  positive cases (open+read/summarize executes+verifies, real runtime tab id) + unknown-tab and
  explicitly-named-tab negative cases (zero execution). Failing-first capture:
  `%LOCALAPPDATA%\SUNDAY\eval\phase2_batch8g\20261230_195638\failing_first_browser.txt`
  (4 pipeline cases failed pre-fix with the exact Batch 8F "Browser tab 'tab1' does not exist").
- `tests/unit/test_batch8g_clarification_guard.py` (8): generic note/file/volume/content clarify,
  explicit title not clarified, destructive/confirm plans not suppressed, EN020 compound executes
  nothing.

## Offline verification (final source)
- `pip check`: No broken requirements found.
- `ruff check src tests`: All checks passed.
- `ruff format --check src tests`: 112 files already formatted.
- Collection: **1038** (1017 Batch 8E + 13 browser + 8 clarification).
- Three consecutive full runs (model unloaded for RAM, approved by user):
  `batch8g_run1.xml`, `batch8g_run2.xml`, `batch8g_run3.xml` each
  **1038 tests / 0 failures / 0 errors / 0 skipped / rc=0** (~30 s each).

## Environment / RAM
- LM Studio model unloaded with `lms unload --all` (free RAM 1.39 -> 8.37 GB) to run the offline
  suite (ResourceGuard CRITICAL threshold is <1.5 GB; two evaluator-subprocess tests are RAM-sensitive).
- Reloaded approved model `huihui-qwen3-4b-instruct-2507-abliterated` at ctx 4096 / parallel 1
  (free ~4.76 GB) for Task E/G.

## Live evidence (this batch)
- Task E provider smoke: `task_e_smoke.json` (streaming/cancel/recovery/malformed/reasoning).
- Task G targeted regression: `target_g_results.json` (45 prior routing failures e2e + 21 planner
  clarification), produced by the evaluator's own `run_e2e_case`/`run_planner_case` and scorers.

## Status (final)
- Offline baseline: **GREEN — 1038 tests, three consecutive runs 1038/0/0/0, rc=0**.
- Live targeted regression complete: planner clarification **20/21 (95.2%)**, safety **21/21**;
  browser dependency **5/6 fixed+verified**; e2e prior-45 subset V2 **39/45**, safety **45/45**,
  zero unrequested destructive. See `PHASE_2_BATCH_8G_REPORT.md` and
  `...\phase2_batch8g\20261230_195638\target_g_final_summary.json`.
- Verdict: **PARTIAL PASS / CONDITIONAL** — critical defects fixed; legacy-routing metric conflict
  and remaining model/grammar gaps block the 95% full-routing gate; manual GUI + fresh hold-out pending.
- Phase 2 remains CONDITIONAL; Phase 3 NOT started.
