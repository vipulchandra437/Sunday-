# PHASE 2 BATCH 6C - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 6C - evaluation scoring integrity, dataset identity, privacy |
| Status | **PASS OFFLINE within its tested scope** |
| Evaluator version | 2.2.4 |
| Latest suite | **817 passed** in three consecutive runs (0 failed, 0 errors, 0 skipped) |
| Dependency / lint / format | PASS (`pip check`, `ruff check src tests`, `ruff format --check src tests`) |
| Live evaluation | NOT RUN after these changes |

## Sub-batches

| Sub-batch | Correction | Result |
|---|---|---|
| 6C-1 | Clarifications are scored from the actual message; a wrong subject fails V2 | PASS offline |
| 6C-2 | Raw-byte and LF-normalized dataset identities recorded separately; EVAL-001 explained | PASS offline |
| 6C-3 | Persisted records keep counts instead of note titles/paths/tab ids; plan argument values removed from previews; `final_preview_kind` retained | PASS offline |
| Closure | `EVALUATOR_VERSION` 2.2.4 with a regression proving 2.2.3 records are ignored | PASS offline |

## Evidence

- `dataset.sha256` = normalized UTF-8 text (checkpoint compatibility);
  `dataset.sha256_raw_bytes` = on-disk bytes. The historical `194945a1...` and the on-disk
  `bae4f70e...` are the same frozen file with LF versus CRLF - no content difference.
- Canary tests: note title and body absent from persisted records; a failure-message canary
  (`CANARY-ERR-8f2c`) absent after redaction; `notes_count` preserved.
- Scoring still uses the full in-memory record: correct clarification passes, wrong-subject
  fails, generic clarification is labelled unverified.

## Explicitly OPEN

- Residual preview privacy risk (SUNDAY's own text up to 200 chars can still be stored).
- Same-family compound detection.
- In-flight execution concurrency verification.
- Multi-step planner accuracy.
- Live acceptance evaluation.
- Manual GUI verification.

Batch 6C is PASS OFFLINE only; Phase 2 remains CONDITIONAL and comprehensive privacy
protection is not claimed.
