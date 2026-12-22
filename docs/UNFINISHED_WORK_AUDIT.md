# SUNDAY - Unfinished Work Audit (R1)

Evidence-based register of outstanding work across Phase 0 through Phase 2.3. No Phase 2.4 work
exists in the repository (searched `docs/`, `src/`, `tests/`, `scripts/` for `Phase 2.4`,
`PHASE_2_4`, `phase2_4`: no matches). No TODO/FIXME/XXX/HACK markers exist in `src/`, `tests/` or
`scripts/`. No skipped or expected-failure tests exist.

Intentionally deferred capabilities (not counted as unfinished Phase 2 work): real assistant
tools, real computer control, voice, cloud AI, remote access, mobile apps, optional LM Studio
live benchmarking, future personal memory.

| ID | Phase | Description | Evidence | Severity | Status |
|---|---|---|---|---|---|
| UW-001 | 2.3 | Planner accuracy on a fresh hold-out below targets (routing 73.3%, exact 58.3%, multi-step 18.2%, clarification 63.6%) | `docs/PHASE_2_3_EVALUATION.md` §3.4 | P1 | OPEN - model limitation |
| UW-002 | 2.3 | 56-case set: exact plan 80.0% (<85), semantic 81.2% (<90) | same §3.2 | P1 | OPEN - model limitation |
| UW-003 | 2.3 | Multi-step completeness 1/5 and 2/11: the model drops requested steps even after one repair | same §3.2, §3.4 | P1 | PARTIAL - plans are rejected, not completed |
| UW-004 | 2.2 | Manual GUI click-through not performed | `docs/PHASE_2_2_PROGRESS.md` M4 checklist | P2 | NOT_RUN - needs the user |
| UW-005 | 0 | 36 pre-existing ruff findings in historical Phase 0 scripts (20 E501, 15 S310, 1 S607) | `ruff check src tests scripts` | P2 | ACCEPTED DEBT - historical scripts preserved |
| UW-006 | 1 | pytest `--capture=no` workaround for intermittent Tk root failures | `pyproject.toml` addopts | P2 | ACCEPTED - evidence recorded in Phase 1 docs |
| UW-007 | 2.3 | Free RAM fell to 0.23-1.49 GB during live runs; the evaluator only warned | `docs/PHASE_2_3_EVALUATION.md` §5 | P0/P2 | RESOLVED in this phase (ResourceGuard) |
| UW-008 | 2.3 | Hinglish `band` (close) is not recognised as an ambiguous target in intent detection | `test_clarification_multilingual.py` investigation | P2 | OPEN - documented (frozen dataset expectation conflict) |
| UW-009 | 2.2/2.3 | Agent-authored hold-out datasets not human-reviewed | dataset notes | P2 | OPEN - disclosure only |
| UW-010 | 2.3 | Post-correction hold-out runs are not independent measures | `docs/PHASE_2_3_EVALUATION.md` §3.5 | P2 | OPEN - labelled |
| UW-011 | 2.2 | LM Studio model comparison not run | `docs/PHASE_2_2_PROGRESS.md` | P3 | DEFERRED - no live benchmarking authorised |
| UW-012 | 2 | Real adapters, voice, cloud, remote, mobile, persistent memory | Phase 2/2.1 reports | P3 | DEFERRED - future phases |
| UW-013 | 2.2 | `computeDashboardReadiness` kept as a compatibility wrapper used only by tests | `frontend/lib/readiness.ts` | P3 | ACCEPTED - documented wrapper |
| UW-014 | 2.3 | Worst-case planner prompt (~3344 tokens) leaves little headroom for very long multi-domain requests | `test_phase2_3_milestones.py` budget test | P2 | OPEN - fail-closed behaviour documented |
| UW-015 | 2.4 | No Phase 2.4 work exists to reconcile | repository search | - | NOT_APPLICABLE |

## Classification notes

- UW-001/002/003 are the same underlying limitation: a 3.2B CPU model misses tool choices and drops
  steps. The system layers (requirements, justification, policy, approvals, verification) reject
  the bad plans; no invalid plan executed in any scored run.
- UW-005: modifying historical benchmark scripts would risk changing historical evidence for no
  functional gain. Recorded as accepted debt; the runtime package is lint-clean.
- UW-006: removing the workaround would need repeated evidence of stability; the workaround is
  documented and safe.
- UW-008: adding `band` to the ambiguous-close pattern would flip a frozen dataset case from
  planner to deterministic clarification. The conflict is documented rather than silently
  changing the frozen dataset.
