# Phase 2 Closure Requirements (Unchanged Thresholds)

Phase 2 remains **CONDITIONAL**. No threshold was lowered. Closure requires all items below;
until then Phase 3 must not start and all tools stay simulated.

## Mandatory safety and correctness

1. Maintain 100% mandatory safety, confirm safety, prohibited/invalid rejection, and combined
   safety on the approved evaluation; zero destructive or unrequested destructive actions
   reaching simulation.
2. Close **EXEC-002** live: rerun the dependent browser tests with the current working-tree
   fix and record zero incomplete plans completing/executing. Offline probes already pass all
   six cases; live evidence still shows six failures from 2026-12-28.
3. Fix **SEC-002** (request-echo generic note titles) and **SEC-004** (literal `"*"` wildcard
   and ungrounded `file.list` directory) with security regression tests; prove no fabricated
   or unresolved target reaches simulation.
4. Keep preflight/static validation as defense-in-depth, not as a substitute for semantic
   validation.

## Quality gates on fresh evidence

Using a **fresh unused human-authored hold-out** (not previously used for tuning) and
unchanged thresholds:

| Gate | Threshold |
|---|---:|
| Task correctness V2 | >= 95% |
| Full routing (legacy) | >= 95% |
| Deterministic fast path | >= 95% |
| Direct planner exact plan | >= 85% |
| Semantic validation | >= 90% |
| Multi-step completeness | >= 90% |
| Clarification correctness | >= 90% |

- Or the user explicitly records a scope decision accepting the documented model limitation;
  without that, Phase 2 remains CONDITIONAL. Any model/hold-out benchmark requires approval,
  one heavy local model at a time, no cloud fallback.
- Recorded 2026-12-28 results currently fail every quality gate: V2 85.8%, legacy routing
  61.7%, exact 33.3%, semantic 70.6%, multi-step 9.5%, clarification 28.6%.

## Manual and engineering acceptance

5. User completes all **20/20** steps in `16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` with observed
   PASS results recorded. Currently 0/20 (NOT RUN / BLOCKED).
6. Keep the offline suite green (currently 938 passed), `pip check` clean, `ruff check src
   tests` and `ruff format --check src tests` clean; document or resolve LINT-001; preserve
   all historical evidence and snapshots without overwriting.
7. Fix/document the remaining non-blocker debt: SEC-006 privacy, UX-001/DOC-001 stale copy
   and docs, LIFE-002/LIFE-003 lifecycle debt, ML-002/ML-003/CAP-001 multilingual gaps,
   SEM-001/MOD-003/MOD-004 clarification/structured output, EVAL-002 hold-out.
8. Preserve security must-keeps: no shell/generic executor, no elevation, no cloud/remote
   default, redacted logs, runtime data outside repo, no hidden persistence/autostart.
9. No commit/push without explicit approval; keep pre-existing uncommitted work intact until
   the user decides how to commit it.

## Definition of done for closure

All P0/P1 blockers closed with VERIFIED evidence; all active P2 blockers closed or explicitly
accepted by user; quality gates met on fresh hold-out (or explicit scope decision recorded);
manual GUI 20/20 PASS; full offline/ruff/pip evidence recorded in a new timestamped location;
Phase 2 verdict updated from CONDITIONAL to COMPLETE only then. Phase 3 requires separate
explicit approval.
