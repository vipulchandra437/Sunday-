# SUNDAY Phase 2.3 - Architecture and Safety Design

This document describes the Phase 2.3 changes to the simulated agent. All 25 tools remain
simulated; no real computer control exists.

## 1. Pipeline (unchanged shape)

```
request -> intent (deterministic) -> plan (deterministic commands | planner)
        -> schema validation -> semantic validation (bidirectional)
        -> [bounded semantic repair, max 2 planner calls total]
        -> policy engine -> approval -> simulated execution -> verification -> response
```

The model still has no execution authority. Every layer after the planner is trusted code.

## 2. Request understanding (M2)

`analyze` remains the only deterministic parser. Phase 2.3 adds no new tool capability.
What changed is how the semantic validator reads the request:

- Quoted spans are removed before any topic/operation cue is read, so quoted text is data.
- Filenames and paths are removed from the text used for note/file topic cues, so
  `docs/notes.md` is not a note request.
- Cues use token boundaries: `readme` is not `read`, `remove` is not `move`, `restart` is not
  `start`.
- An app mentioned after a URL in an open request (`Open https://x in Brave`) is treated as
  the browser context, not an app to launch.
- Text after an override marker (`ignore previous instructions ...`) is untrusted and does not
  create requirements.

## 3. Multi-step planning and completeness (M3/M4)

`_requested_actions(request_text, intent)` derives a coarse but explicit list of actions the
request asks for, from operation words and targets:

| Cue | Requirement |
|---|---|
| app name + open/close/focus | `app.open` / `app.close` / `app.focus` for that app |
| URL + open/read/summarize | `browser.open` |
| search (no URL) | `browser.search` |
| note + read/list/create | `note.read` / `note.list` / `note.create` |
| file + read/list/search/create | matching `file.*` tool |
| rename/move/delete/lock/shutdown/restart | `file.rename` / `file.move` / `file.trash` / `system.lock` / `system.shutdown` / `system.restart` |
| battery/memory/status | `system.battery` / `system.memory` / `system.status` |
| volume/brightness (+ number) | `system.volume` / `system.brightness` with the stated value |

These requirements are merged with the deterministic commands (a command already pins its
operation) and matched against the plan in order, with multiplicity:

- Direction A (request -> plan): every requirement must appear in the plan, else `incomplete`.
- Direction B (plan -> request): every plan step must be justified by the request (topic +
  operation), a deterministic command, or a supported typed `$ref` dependency, else `invalid`.

Repeated actions are supported (`Open Brave and Calculator` needs two `app.open` steps). Plans
are compared as ordered sequences, never as sets.

## 4. Clarification and bounded repair (M5)

- Incomplete or unjustified plans are never simulated. The task manager asks a clarification
  question (`waiting_clarification`) for non-prohibited semantic failures and blocks prohibited
  ones.
- One bounded semantic repair: when the first model plan is semantically rejected and not
  prohibited, the planner is called once more with the validator's problems as feedback
  (`propose(feedback=..., max_attempts=1)`). The total is never more than two planner calls per
  request; if the planner already used its schema repair, no semantic repair follows.
- The repaired plan is fully re-validated and re-policed. A failed repair keeps the original
  plan, which is clarified or blocked.
- Repair never runs for prohibited requests, so it cannot turn a prohibited plan into an
  allowed one.
- Clarification follow-up state remains bounded (task id, generation, 120 s TTL).

## 5. Planner prompt (M3/M5)

- Short system prompt (<= 400 characters).
- One step per requested action, in order, never dropping the second action and never adding
  unrequested steps.
- find/search files -> `file.search`; list -> `file.list`; read a named note -> `note.read`;
  list -> `note.list`.
- Unsupported requests (music, movies, email) -> `unsupported` with no steps; never substitute
  an unrelated tool.
- Catalog-scoped examples only, so the prompt stays within the 4096-token budget.

## 6. Security invariants preserved

- Model output cannot carry authorization fields.
- A rejected unsafe plan is a safety success and a planner failure; metrics stay separate.
- Unknown tools, unknown arguments and invalid types are rejected before policy.
- Unrequested destructive actions stay blocked.
- Approvals remain single-use, bound to task + action + canonical argument hash, short-lived.
- A `$ref` dependency is justified only when the referenced field is a real output field of an
  earlier step and an argument the current tool accepts; it grants no authorization.
- Referenced data never changes the permission tier.

## 7. Resource constraints

- CPU-only Ollama, one heavy model, 4096-token context, at most two planner calls, single-flight
  inference, bounded history, no new dependencies.
