# SUNDAY Correction C2 - Architecture

## Layers (unchanged structure, extended behavior)

```
request
 -> intent (deterministic): clause split (quotes protected) -> per-clause matching
    -> shared application-open verb propagation -> commands + restrictions
 -> plan: deterministic commands | structured planner (max 2 calls)
 -> schema validation -> semantic validation
    (bidirectional requirements + justification + target grounding)
 -> bounded semantic repair (non-prohibited only)
 -> policy engine -> approval -> simulated execution -> verification
```

## Deterministic multi-command construction

- `_split_clauses` splits on the existing multilingual conjunctions but never inside a quoted
  span: a sentinel protects quoted content during the split and the original text is restored.
- `_propagate_shared_open` fills an adjacent verb-less clause that names exactly one
  application, only when the neighbouring clause already opened an application. It never
  crosses negation, quoted content or another action word, so:
  - "Open Brave and Calculator." -> open Brave, open Calculator.
  - "ब्रेव और नोटपैड खोलो।" -> open Brave, open Notepad.
  - "Open Brave and do not open Calculator." -> open Brave + restriction.
  - "Open Calculator and then focus Calculator." -> unchanged (focus is not open).

## Clarification category

`clarification_question(request_text, problems)` chooses the family from the request
(file/note/app cues) and only falls back to the tool named in the validation problem. This is
why "फ़ाइल खोलो।" now asks the Hindi file question even if the model proposed an app tool.

## Evaluation separation

- Path A (raw model): `--mode planner-only`.
- Path B (complete system): `--mode end-to-end`.
- Path C (strategy): per-record `deterministic_route`, deterministic/model-routed metrics and
  model-call counts in every results file.

No runtime code inspects benchmark ids, dataset paths or expected answers.
