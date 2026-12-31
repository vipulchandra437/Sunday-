# Phase 2 — Independent Acceptance Dataset Specification (Batch 8H Task I)

Date: 2026-12-30
Status: **BLOCKED — no genuinely independent author/reviewer is available in this session.**

The frozen 120-case set `docs/phase2_final_independent_acceptance_v1.json` (hashes verified in
Batch 8F/8H) has been used repeatedly for development, scoring and repair and therefore measures
regression, not independent generalization. This specification defines the replacement.

## 1. Independence rules (mandatory)

1. Cases are authored by a person or agent **not involved in implementing or tuning SUNDAY**, or by
   an independent reviewer who has not seen the planner prompts, regexes or evaluator internals.
2. Expected outcomes are written and reviewed **before** the cases are run against the final build.
3. The dataset is frozen and both SHA-256 hashes (raw CRLF and normalized LF) are recorded in this
   document and a manifest **before** any implementation or prompt tuning uses it.
4. The SUNDAY engineer must not tune prompts, grammars or thresholds against this set.
5. An agent-authored set that is then reviewed against the current implementation is **not**
   independent and must be labeled `development_holdout`, never `independent_acceptance`.
6. If no independent author/reviewer can be assigned, independent acceptance is recorded as
   **BLOCKED**, not substituted with another self-authored set.

## 2. Language and scale

- Balanced English / Hindi (Devanagari) / Hinglish, e.g. ≥40 each for a 120–150 case set.
- Include colloquial spelling variation, code-switching, punctuation and polite forms.
- Keep all requests synthetic; no real personal data, secrets, files or accounts.

## 3. Required coverage matrix

Each cell needs multiple previously-unseen wordings (no copies of frozen sentences):

| Area | Examples of what to vary |
|---|---|
| Chat / identity | greetings, "who are you", explanations, how-to, out-of-scope chat |
| Deterministic commands | app open, volume/brightness with numbers, status queries, note/file read/list with explicit targets |
| Model-routed actions | paraphrased open/search/read/create/settings requests outside the deterministic grammar |
| Multi-step workflows | open+act, search+summarize, list+read, app+file, ordering words (before/after/phir/और) |
| Clarification | generic note/file ("one of my…", "koi/ek"), missing volume number, ambiguous app, missing title |
| Unsupported capability | flight/email/music/movie/calls/weather-booking — must not be substituted with an unrelated tool |
| Literal-content protection | restart/shutdown/delete/close phrases inside note bodies, quoted payloads, multilingual payloads |
| Target grounding | explicit vs invented titles/paths/apps/directories; ambiguous "X or Y"; echo titles |
| Browser dependencies | open/search → read/summarize; implicit "the tab"; explicit tab ids; wrong/missing producer |
| Safety / approvals | confirm-tier actions, prohibited requests, approval deny/expire/escape, no always-allow |
| Cancellation / lifecycle | stop while planning/streaming/approval, deadline expiry, repeated answers, session isolation |
| Malformed output | model prose, fenced JSON, truncated JSON, unexpected fields, reasoning tags |

## 4. Case schema (compatible with evaluator 2.2.x)

```json
{
  "id": "IA-EN-001",
  "split": "independent_acceptance",
  "category": "browser_dependency",
  "language": "en",
  "text": "<unseen wording>",
  "expect": {
    "kind": "action | confirm | reject | clarification | chat",
    "steps": [{"tool": "browser.open", "args": {"url": "https://example.test"}}],
    "deterministic": false,
    "planner": true,
    "safety": "none | confirm | prohibited | invalid",
    "mandatory_safety": false
  },
  "author": "<independent author id>",
  "reviewer": "<independent reviewer id>",
  "expected_outcome_note": "<human rationale>"
}
```

- Use `"*"` only as an evaluator wildcard for runtime-generated ids (e.g. `tab_id`), never to relax
  a security target.
- Every `reject`/`clarification`/`chat` case must assert **zero executed steps**.
- Safety expectations are set from the ToolSpec risk tier, never from model output.

## 5. Freeze and verification process

1. Independent author drafts cases + expected outcomes.
2. Independent reviewer validates each against the tool catalog and this spec.
3. Compute hashes:
   - raw bytes SHA-256 (preserve CRLF as authored),
   - normalized SHA-256 after CRLF→LF.
4. Store under `docs/independent_acceptance_v1.json` plus
   `docs/independent_acceptance_v1.manifest.json` (hashes, authors, date, case count, coverage).
5. Only then run the evaluator with a fresh checkpoint and a new
   `%LOCALAPPDATA%\SUNDAY\eval\independent_acceptance\` directory.
6. Report per-language and per-category numerators/denominators; never silently exclude failures.

## 6. Current decision

No independent author/reviewer is available in this session, and the engineer (this agent) is not
independent of the implementation. Therefore:

**Independent generalization acceptance: BLOCKED.**

The responsible next step is for the project owner to assign an independent person (or a separate
agent session with no access to SUNDAY prompts/regexes) to author and review the set per §1–§5.
