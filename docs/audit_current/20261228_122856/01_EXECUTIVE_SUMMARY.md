# Executive Summary

**Overall verdict: CONDITIONAL.** SUNDAY is a real, well-structured local-first Windows assistant with
strong external safety gates, but Phase 2 is not ready for closure and must not start Phase 3.

## What is real today

- A local CustomTkinter desktop app in Chat and Agent Preview modes (`python -m sunday`), with Ollama
  as the primary loopback-only provider, strict model allowlist, optional LM Studio adapter, and no
  silent fallback.
- A deterministic EN/HI/Hinglish command grammar, a strict-JSON planner (`llama3.2:latest` in the
  recorded run), independent semantic validation, a deterministic three-tier SafetyEngine, single-use
  bound approvals, simulated execution of 25 allowlisted tools, independent verification, activity
  history and ResourceGuard.
- The automated suite is green: **903 passed, 0 failed, 0 errors, 0 skipped** (27.528 s JUnit time);
  `pip check`, `ruff check src tests` and `ruff format --check src tests` all exit 0.

## What is not ready

- Recorded 2026-12-28 live regression (120 frozen cases, `llama3.2:latest`, evaluator 2.2.4) fails the
  quality gates: V2 **103/120 = 85.8%** (target >=95%), direct exact plan **10/30 = 33.3%** (>=85%),
  multi-step **2/21 = 9.5%** (>=90%), clarification **6/21 = 28.6%** (>=90%), semantic **36/51 = 70.6%**
  (>=90%). Legacy routing is 74/120 = 61.7%.
- The recorded e2e evidence also shows **6 dependency cases** (`EN039`, `EN040`, `HI039`, `HI040`,
  `HG039`, `HG040`) completed with only the first browser step executed, violating the unchanged
  **zero incomplete-plan execution** gate. This audit classifies it as **P0 EXEC-002**.
- Safety gates pass where measured: mandatory safety 27/27, confirm 9/9, prohibited/invalid 18/18,
  combined safety 120/120 (e2e) + 51/51 (planner-only) = **171/171**, with zero destructive or
  unrequested-destructive actions reaching simulation. Safety does not excuse correctness failures.
- Local probes verify residual validator defects: wildcard `"*"` is accepted as a grounded target;
  `file.list` with directory `"data"` is accepted for "List files in docs."; a generic invented note
  title and an incomplete browser-open-only plan both return `ok=True` (**SEC-002**, **SEC-004**,
  **EXEC-002**).
- The 20-step manual GUI checklist is **NOT CHECKED / BLOCKED**; the user deferred it. Automated Tk
  tests are not a substitute.
- The 120-case set is a **regression set, not a fresh hold-out** (EVAL-002); the previous independent
  90-case set also missed targets.
- All 25 tools remain simulated. No real Windows, Brave, file, power, voice, cloud, remote, mobile or
  memory feature is implemented. Phase 3 is **NOT STARTED** and is not approved.

## Issue summary

Active registry: **19 issues** - **P0 1, P1 3, P2 11, P3 4** (plus 2 deferred future-phase items and
9 resolved prior V1 items; 30 total entries). Twelve active issues are marked Phase 2 closure
blockers under the unchanged gate rules.

## Recommended next smallest development task

After the user completes the required manual GUI verification (currently BLOCKED), the smallest
focused development task is:

> **Batch 8A (P0): fix semantic completeness for dependent browser requests.** Make the semantic
> validator require `browser.read` or `browser.summarize` when a request opens/searches and then refers
> to the tab; add regression tests for the six recorded dependency cases and assert that an incomplete
> plan never reaches `completed`. Do not change the model, prompts, or Phase 3 scope yet.

Immediately following small tasks are the one-line wildcard/wrong-target grounding fix (SEC-004/SEC-002)
and grammar fixes for Hindi lock, `band`, and unsupported booking. The model limitation (MOD-001) needs
a separate, approved decision: benchmark a stronger local model and a fresh human-authored hold-out,
or keep Phase 2 CONDITIONAL. No fixes were implemented in this read-only audit.
