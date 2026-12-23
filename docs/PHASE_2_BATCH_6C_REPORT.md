# PHASE 2 BATCH 6C - REPORT

## Verdict: PASS OFFLINE within its tested scope

101 cases of evaluation-integrity work were closed: scoring correctness, dataset identity and
privacy of persisted evidence. Phase 2 remains CONDITIONAL.

## Corrections

| Area | Before | After | Evidence |
|---|---|---|---|
| Clarification scoring (Issue D) | In-memory score computed before the clarification text was attached, so a wrong subject could pass | The actual message is attached before scoring: wrong subject fails V2, correct passes, generic is `None` (unverified) | `test_wrong_clarification_subject_is_scored_from_the_actual_message` |
| Dataset identity (EVAL-001) | One hash of unclear provenance; historical results not attributable | `sha256_normalized_text` and `sha256_raw_bytes` recorded with encoding/line-ending semantics; the historical values are the same file as LF text vs CRLF bytes | `test_raw_and_normalized_dataset_hashes_are_distinct`, `test_report_records_both_dataset_hashes` |
| Persisted snapshot | Stored note titles, file paths, tab ids | Non-identifying state plus counts (`notes_count`, `files_count`, `tabs_count`, `trashed_count`) | `test_persisted_snapshot_does_not_store_note_titles` |
| Persisted preview | Could quote plan argument values | Every plan argument value replaced with `<redacted>`; `final_preview_kind` keeps the category | `test_failure_preview_redacts_plan_arguments` |
| Checkpoint reuse | Old evaluator records could resume into a new report | `EVALUATOR_VERSION` 2.2.4; records from 2.2.3 are ignored and counted | `test_old_evaluator_version_records_are_ignored` |

## Validation

817 tests passed in three consecutive full runs; `pip check`, `ruff check src tests` and
`ruff format --check src tests` all pass.

## Remaining limitations

The preview text is still stored when it contains no plan argument value, so privacy protection
is improved but not comprehensive. No live model acceptance run was performed. Historical
result files keep their original content by design.
