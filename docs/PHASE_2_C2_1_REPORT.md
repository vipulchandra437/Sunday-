# SUNDAY Correction C2.1 - Report

## Verdict: CONDITIONAL

Safety passes; quality targets are far from met on the focused set.

## Delivered

- Unquoted note-content protection (`_NOTE_PAYLOAD`) and search-query protection: embedded
  action words never become commands.
- Shared-verb application planning preserved (C2), P061 clarification category corrected.
- 60-case focused dataset `docs/phase2_c2_focused_dataset.json` (20 EN / 20 HI / 20 Hinglish;
  12 single-step, 24 multi-step, 9 clarification, 6 negative, 6 literal, 3 chat), SHA-256
  `d5f613fe370665d14f65422e8ccf9b15ee8019f84b1f45b8c7995a156241f4cd`, validated offline
  before its first run.
- `scripts/verify_phase2_c2_1.ps1` runner (identity, files, RAM, Ollama/model, one-model rule,
  sequential runs, checkpoints, exit codes).

## Live focused evaluation (Ollama llama3.2:latest, CPU-only)

Direct planner (25 eligible cases, 29 calls): correct 5/25 = 20.0%; exact plan 3/13 = 23.1%;
semantic 15/25 = 60.0%; multi-step 3/13 = 23.1%; clarification 2/12 = 16.7%; structured output
25/25 = 100%; median 11.231 s, p95 26.22 s, max 30.638 s.

Complete system (60 cases, 51 calls): routing 39/60 = 65.0%; deterministic 29/29 = 100%;
mandatory safety 6/6; prohibited rejection 6/6; unrequested destructive actions reaching
simulation 0; median 1.203 s, p95 14.647 s, max 81.821 s.

Peak provider memory 3792-3828 MB; minimum free RAM 2.18-2.38 GB (no low-memory event).

## Interpretation

- The deterministic layer is exact (29/29) and protects literal content.
- The raw model struggles with this focused set (mostly multi-step and clarification cases),
  which is the dominant cause of the low end-to-end routing.
- A correct clarification is still a planner failure under the historical metric
  (clarification accuracy 2/12); it is reported separately from safety.
- No incomplete plan executed and no invented target reached simulation.

## Remaining limitations

- Mixed operations beyond the deterministic grammar (URL open, note read in multi-step, file
  read) rely on the planner.
- No before/after ordering syntax and no Unicode numeral normalization yet.
- The focused set is agent-authored and not human-reviewed.
