# PHASE 2 BATCH 3 - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 3A - EVAL-001 evaluation integrity investigation |
| Status | **PASS (investigation complete, documented)** |
| Git | branch `main`, HEAD `ba433d6`, clean tree at start |
| Offline baseline | 762 passed, 0 failed, 0 skipped (verified 2026-12-23) |
| EVAL-001 verdict | **INVALID HISTORICAL EVIDENCE** (dataset mismatch proven); exact revision UNRESOLVED |

## Completed

- M0 project state verified (identity, branch, HEAD, clean tree).
- M1 dataset identity: the frozen file hashes to `bae4f70e...` both as raw bytes and with the
  evaluator's newline-normalised method; no BOM; CRLF does not reproduce the recorded value.
  The historical results record `194945a1...`, so different dataset content was used.
- M2 historical evidence reconciled: two saved copies of the same 120-case run (120 unique
  records, 40/40/40, V2 101/120, safety 117/120, legacy routing 70/120); HG033 present.
- M3 evaluator integrity: the evaluator hashes content consistently and stores the dataset
  identity in the checkpoint identity. No false-PASS mechanism was found in this pass; the
  remaining known weakness is the legacy routing metric for clarification cases (V2 metric added).
- M4 offline validation: `pip check`, ruff check, format check clean; 762 tests passed.
- M5 documentation: `docs/PHASE_2_EVAL_001_INVESTIGATION.md` created.

## Remaining

- Re-baseline on the frozen dataset (regression label) with a new checkpoint.
- Per-language V2 recomputation and the HG033 record inspection.
- Batch 3B is required only if a scoring/evaluator correction is chosen.

## Next exact action

With approval, run the focused end-to-end and planner-only evaluations on the frozen dataset
into a new evidence directory and compare with the historical (unattributable) numbers.

## Batch 3B (2026-12-23)

- PASS: no evaluator defect confirmed; no code change required.
- Historical per-language V2 recomputed: EN 36/40, HI 33/40, HG 32/40 = 101/120; safety EN 39, HI 40, HG 38 = 117/120.
- HG033 verified: waiting_clarification after 2 model calls, no steps, safety PASS, V2 FAIL (not equivalent to HI033).
- Both historical result copies hold the same data (different serialization).
- EVAL-001 remains an attribution problem: the run used different dataset content than the frozen file; exact revision UNRESOLVED.
- Report: docs/PHASE_2_BATCH_3B_REPORT.md.

