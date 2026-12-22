# Code Quality Audit

Reviewed architecture and selected modules (`intent.py`, `semantic_validator.py`,
`task_manager.py`, `planner.py`, `policy.py`, `registry.py`, `resources.py`, providers).

## Strengths
- Clear layers and dependency direction: UI -> task manager -> intent/planner -> validator ->
  policy -> executor -> verifier. Providers never receive executors or OS handles.
- Strict typed boundaries (Pydantic v2 models, `StrictModel`, forbidden trust fields).
- Small modules with one responsibility; typed exceptions; no bare `except` swallowing.
- Security controls are independent, and the evaluator is separate from runtime code.

## Findings
| Area | Observation | Severity | Recommendation |
|---|---|---|---|
| Regex-heavy intent parsing | `intent.py` is ~700 lines of overlapping patterns; cue leakage ("नोटपैड"), shared-verb heuristics | P2 | Add word-boundary/negative-lookahead helpers and a per-clause typed representation incrementally |
| Duplicated matching | Multiple pattern families with similar capture logic | P2 | Extract a small helper for verb/target extraction |
| Large modules | `task_manager.py` (~780 lines), `semantic_validator.py` (~800 lines) | P2 | Split orchestration from validation helpers only if it grows further |
| Hardcoded assumptions | English-centric verbs in prompts; note inventory in the simulation | P2 | Keep documented defaults; extend per-language cue tables |
| Fragile ordering rewrite | `_ordering_rewrite` string manipulation | P2 | Add more negative tests before extending markers |
| Dead code | None found in `src/` (no TODO/FIXME markers; no unused modules identified) | - | - |
| Thread safety | Task manager uses a lock and a single worker; approval consumption is atomic | Good | Keep |
| Error handling | Typed provider errors; cancellation tokens | Good | Keep |
| Type safety | `from __future__ import annotations`, typed models; no `Any` abuse in core contracts | Good | Keep |
| Extensibility | Registry-driven tools make real adapters feasible | Good | Add adapter contracts in Phase 3 design |

## Verdict
Architecture is appropriate for the current scope and should be extended, not rewritten.
Technical debt is concentrated in the intent grammar and the model-dependent planning path.
