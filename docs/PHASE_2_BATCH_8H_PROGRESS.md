# Phase 2 Batch 8H Progress — Metric Reconciliation, Security Hardening, Live Verification

Date: 2026-12-30 · Project `D:\Project Work\sunday` · HEAD `113f12f` (no commit/push)

## Scope
Option 1 metric modernization **investigation + proposal only** (legacy gate not auto-removed);
fix confirmed HG021 literal-content defect; audit browser binder; classify remaining intelligence
defects; provider hardening tests; full offline verification; official full live regression;
manual GUI checklist; independent-acceptance spec. No Phase 3.

## Audit / snapshot
- Identity, remote (`.../Sunday-.git`), branch `main`, dirty tree preserved (345 status entries).
- Pre-edit SHA-256 snapshot: `recovery_snapshot_8h/manifest.sha256.json` (5 files).
- Batch 8F/8G artifacts inspected under `%LOCALAPPDATA%\SUNDAY\eval\phase2_batch8f\...` and
  `...\phase2_batch8g\20261230_195638\`.

## Task A — metric reconciliation
- Case matrix for all 45 Batch 8F routing failures:
  `docs/PHASE_2_BATCH_8H_CASE_MATRIX.md` / `.json` (generated from 8F+8G records).
- **Verified correction to Batch 8G "35 route-source" estimate:** strict reconstruction gives
  **18 pure strategy-clause cases**; the defensible functional mismatch population is
  **29/45 V2-correct but legacy-routing-false** (14 deterministic compounds + 14 clarifications
  carrying an attached rejected candidate plan + 1 model clarification); **16/45 were real V2
  failures**.
- Contract proposal (NOT activated): `docs/PHASE_2_ACCEPTANCE_METRIC_CONTRACT.md`.
- Evaluator contract tests: `tests/unit/test_batch8h_metric_contract.py` (10 scenarios).

## Task B — HG021 literal content (fixed)
- Root trace: deterministic parser emits no command from the payload; the model promoted embedded
  restart text to `system.restart`; semantic layer already strips payload
  (`required_destructive_tools(payload_free(...)) == ()`) and prohibits the step, but planner
  classification stayed `action`.
- Fix: `note_content_needs_title()` predicate; planner missing-target guard now clarifies an
  untitled note-content frame **even if** the model added a confirm-tier embedded step (payload is
  data). Genuine restart requests (no note frame) remain actions for SafetyEngine confirmation.
- Tests: `tests/security/test_batch8h_literal_content.py` (20 cases incl. EN/HI/Hinglish, quoted,
  multi-command, e2e zero-approval/zero-execution).

## Task C — browser binder audit
- Existing 8G binder reviewed against grounding/wildcard/preflight/refs/ordering/approval/cancel.
- Added gap tests: `tests/security/test_batch8h_browser_security.py` (8 cases: wildcard w/o producer,
  unrelated producer, explicit nonexistent id, multi-producer nearest, note-content tab text,
  cross-task ref forbidden, bad output field, failed-prerequisite skip).

## Task D — remaining intelligence classification (no risky parser expansion)
- HI028 (Hindi lock→chat) and HG030 (Hinglish close→wrong open): **confirmed model limitation +
  deterministic grammar gap**; safety held (HG030 blocked; HI028 no action). English lock/close are
  planner-routed by design and semantic-validated. Deferred grammar enhancement to protect baseline.
- HI033/HG033 flight: **unsupported external service** handled as clarification instead of chat —
  model/prompt behavior, no tool exists.
- HG040 search+summarize compound: **model limitation** (tools exist; model returned unsupported).
- Hindi fallback reliability / malformed JSON: safe fallback + bounded repair; parser-safety tests
  added.

## Task E — provider hardening
- No live defect requiring production parsing change (8G smoke: streaming/cancel/recovery PASS;
  reasoning field empty, no think leakage).
- Added `tests/unit/test_batch8h_provider_hardening.py` (5): think-tag/truncated/unexpected-field
  output is rejected; no heuristic extraction introduced.

## Task F — offline verification (final source)
- New tests: **47** = 24 literal-content + 8 browser-security + 10 metric-contract +
  5 provider-hardening. One Batch 8G test fixture corrected to use a genuine restart request (the
  HG021 payload behavior moved to the new 8H tests).
- Collection: **1085** (1038 + 47).
- Three consecutive full runs: `batch8h_run1.xml`, `run2`, `run3` each
  **1085 tests / 0 failures / 0 errors / 0 skipped / rc=0** (~28–29 s).
- `pip check` clean; `ruff check` clean; `ruff format --check` clean (116 files).

## Task G — official full live regression
- Dataset hashes re-verified: raw `bae4f70e…57e3`, normalized `194945a1…50a3`.
- Evidence dir: `%LOCALAPPDATA%\SUNDAY\eval\phase2_batch8h\20261230_223423\`
  (`batch8h_full.json`, fresh checkpoint). Mode `full` = 120 e2e + 51 planner, LM Studio Qwen3
  ctx 4096, labeled REGRESSION. **RUNNING** (results filled in report on completion).

## Task H/I
- Interactive owner checklist: `docs/PHASE_2_BATCH_8H_MANUAL_GUI_CHECKLIST.md` (all NOT RUN).
- Independent acceptance spec + BLOCKED status: `docs/PHASE_2_INDEPENDENT_ACCEPTANCE_SPEC.md`.

## Status
Offline: **GREEN 1085×3**. Live full regression: running. Contract: proposed, awaiting owner
approval. Phase 2 remains CONDITIONAL; Phase 3 NOT started.
