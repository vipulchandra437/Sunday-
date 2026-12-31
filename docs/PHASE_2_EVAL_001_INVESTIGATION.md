# PHASE 2 - EVAL-001 Investigation

Date: 2026-12-23. Read-only: no dataset, evaluator or historical evidence was modified.

## CORRECTION (2026-12-28): RESOLVED - same dataset content

**Verdict superseded: the historical 120-case results used the same dataset content.** The error
in the original analysis below was treating `Path.read_text(encoding="utf-8")` as raw-byte
reading. `Path.read_text()` uses universal newlines, converting the working copy's CRLF bytes
(raw SHA-256 `bae4f70e...`) to LF text (normalized SHA-256 `194945a1...`). `194945a1...` equals
the git blob and the historical evaluator identity. Evaluator 2.2.4 records both
`sha256_normalized_text=194945a1...` and `sha256_raw_bytes=bae4f70e...`; the 2026-12-28 live
regression verified both values.

The historical 120-case evidence is therefore internally consistent with the same dataset content
and is **not** invalid for dataset mismatch. It remains a **regression** measurement because the
dataset had already been run twice and its failures influenced Batches 1-5, not because the
content changed. No historical evidence was modified.

## Original analysis (2026-12-23, superseded and incorrect)

## Verdict: INVALID HISTORICAL EVIDENCE (dataset mismatch proven)

The historical 120-case evaluation was **not** run against the currently frozen dataset.
The exact historical dataset revision is **UNRESOLVED** (the old file content is not preserved).

## Evidence

| Measurement | Value |
|---|---|
| Frozen dataset raw-byte SHA-256 | `bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3` |
| Frozen dataset, evaluator method (text with universal newlines, re-encoded UTF-8) | identical `bae4f70e...` |
| Frozen dataset with CRLF | `0873d648...` (does not match either) |
| BOM | none |
| Recorded dataset identity in the historical results | `194945a1ea064fe36f28c2fef7b3222e339fb7fc45859b057010b0ebfda150a3` |

`scripts/phase2_2_evaluation.py::load_dataset` hashes `sha256(raw.encode("utf-8"))` where `raw`
comes from `Path.read_text(encoding="utf-8")` - i.e. newline-normalised text. The original
investigation incorrectly measured the raw bytes as identical to the normalised text; the working
file is CRLF (`bae4f70e...`), the normalised text is LF (`194945a1...`), and `194945a1...` matches
the git blob and historical evaluator identity. (Superseded by the 2026-12-28 correction above.)

## Historical result files

Two saved copies of the same run exist and contain the same data:

| File | File SHA-256 | Dataset identity | Records | V2 | Safety | Legacy routing |
|---|---|---|---|---|---|---|
| `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_independent_v1\e2e.json` | `7fbb25e5...` | `194945a1...` | 120 unique (40/40/40) | 101/120 | 117/120 | 70/120 |
| `D:\e2e.json` | `4ea6d56c...` | `194945a1...` | 120 unique (40/40/40) | 101/120 | 117/120 | 70/120 |

The totals reconcile with the reported claims: V2 101/120 = 84.2%, safety 117/120. The
per-language claim (EN 36, HI 33, HG 32 = 101) is consistent with the total but was not
recomputed case-by-case in this pass. HG033 is present as a record; its individual outcome was
not re-inspected.

## Trust classification

1. **Internally consistent historical results:** yes (120 unique records, correct language split,
   totals stated above).
2. **Proven to match the frozen dataset:** no.
3. **Independently verifiable:** no - the dataset revision used is not preserved.

## Recommended action

Create a new baseline by re-running the evaluation against the frozen dataset
(`bae4f70e...`) with a new checkpoint identity. Because these cases have already influenced
development, that run must be labelled a **regression** measurement, not a fresh independent
evaluation. No threshold was changed and no historical evidence was overwritten.

Follow-up (2026-12-28): completed against the frozen dataset with evaluator 2.2.4, recording
raw `bae4f70e...` and normalized `194945a1...` in
`%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\`. It is labelled regression in
`docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`; quality gates failed, safety gates passed.
