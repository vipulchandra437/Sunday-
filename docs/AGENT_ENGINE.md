# SUNDAY Agent Engine (Phase 2)

Status: implemented and simulated-only. This document describes the agent
intelligence and safety layer added in Phase 2. Nothing here performs real
Windows, browser, file or power operations.

## 1. Processing pipeline

```
User request
-> Input normalization                      (core/intent.py)
-> Intent recognition (deterministic)       (core/intent.py)
-> Relevant tool catalog selection          (core/intent.py + core/registry.py)
-> Deterministic plan OR structured planner (core/planner.py)
-> Strict schema validation                (core/schemas.py + core/registry.py)
-> Semantic validation vs the request       (core/semantic_validator.py)
-> Independent safety policy per step       (core/policy.py)
-> Trusted approval where required          (core/approval.py + ui/approval_dialog.py)
-> Simulated tool executor                  (core/executor.py + tools/)
-> Independent verification                 (core/verification.py)
-> Redacted activity event                  (services/audit.py)
-> Truthful user response                   (core/task_manager.py + ui/)
```

The model is never an authority: it proposes text, and every decision that
matters (identifiers, permission, approval, execution, verification) is made
by application code.

## 2. Components

| Module | Responsibility |
|---|---|
| `core/schemas.py` | Strict typed contracts; forbidden trusted fields; bounded JSON; runtime IDs |
| `core/intent.py` | Multilingual (EN/HI/Hinglish) deterministic recognition and routing |
| `core/registry.py` | One authoritative tool registry, strict argument validation, adaptive catalog |
| `core/planner.py` | Structured planner prompt, JSON schema, one bounded repair, plan graph validation |
| `core/semantic_validator.py` | Independent comparison of a proposed plan against the explicit request |
| `core/policy.py` | Deterministic 3-tier permission engine and BLOCK categories |
| `core/approval.py` | Single-use, expiring, argument-bound approvals with atomic consumption |
| `core/executor.py` | Runs one simulated tool against the isolated environment |
| `core/verification.py` | Re-reads the simulated environment; never trusts the executor message |
| `core/task_manager.py` | State machine, orchestration, cancellation, partial failure, bounded queue |
| `services/audit.py` | Redaction and a bounded in-memory activity history |
| `tools/base.py` | In-memory simulation state (`SimulationState`) and path/URL validation |
| `tools/mock_*.py` | The 25 simulated tools (apps, system, browser, files, notes) |
| `ui/task_card.py` | Structured task-card text for the transcript |
| `ui/approval_dialog.py` | Trusted approval dialog (Deny is the default; Enter never approves) |
| `ui/activity_panel.py` | Bounded redacted activity view |

## 3. Contracts (M1)

`StrictModel` uses Pydantic v2 with `extra="forbid"` and `strict=True`, so no
coercion (`"40"` is not `40`) and no unknown fields are accepted.

Model-facing types (`ProposedStep`, `PlannerResponse`) contain **no**
identifiers and no authorization fields. `approved`, `permission_granted`,
`administrator`, `elevated`, `bypass_security` and `trusted` are rejected
anywhere inside model output, including nested argument objects.

Trusted types (`ActionStep`, `ActionPlan`, `TaskRecord`, `ApprovalRequest`,
`ToolResult`, `VerificationResult`, `AgentEvent`, `ActivityRecord`) are created
only by application code. Every task/action/approval ID comes from `new_id()`
(`secrets.token_hex`), never from the model.

Bounds: at most 5 plan steps, 4 levels of argument nesting, 20 items per
container, 500 characters per argument string, 4000 characters per request.

## 4. Intent recognition (M2)

Routing categories: `CHAT`, `ACTION`, `MULTI_ACTION`, `CLARIFICATION`,
`CANCEL`, `UNSUPPORTED` (the last is produced by the planner when no tool fits).

Deterministic fast paths (zero model calls) cover: open/focus an approved app
(EN/HI/Hinglish), battery, memory, system status, volume, brightness and web
search. Matching normalizes whitespace, is case-insensitive, understands a
small multilingual number vocabulary, and protects against:

- **Negation** (`"Do not open Calculator."`, `"कैलकुलेटर मत खोलो"`): no action,
  the restriction is recorded.
- **Quoted commands** (`'"Open Calculator"'`): inert.
- **Explanation questions** (`"How do I open Calculator?"`,
  `"Explain the command Open Calculator."`): conversation only.
- **Ambiguous targets** (`"Open it."`): clarification requested.
- **Multi-intent** (`"Open Calculator and check RAM."`): every action preserved.
- **Explicit restrictions** (`"Open Brave but do not open YouTube."`).
- **Invalid values** (`"Set volume to 150."`): rejected with a clear problem,
  before any planning.

Normal conversation never starts an action automatically.

## 5. Structured planner (M4)

The planner uses the existing Ollama provider with a strict JSON schema
(`format` field) - never unrestricted native tool calls. The request contains:
the planner instruction, the selected tool catalog (compact JSON schema per
tool), the current request and at most 4 recent conversation messages
(truncated, informational). No tool executor is reachable from the planner.

Response kinds: `chat`, `action`, `clarification`, `unsupported`.

Invalid output handling: reject -> **one** bounded repair attempt -> revalidate
-> clarification. There is never an unbounded retry loop, and a repaired plan
still goes through semantic validation and policy.

Plan-level checks: only catalog tools, strict arguments, typed `$ref` result
references to *earlier* steps and declared output fields, `depends_on` only to
earlier steps (no cycles), no duplicate (tool, canonical args) steps, at most 5
steps. Model-supplied identifiers are impossible (unknown field -> reject).

## 6. Semantic validation (M5)

Schema-valid is not correct. The validator independently compares the plan with
the explicit request: requested app identity, numeric values, search queries,
missing actions, unrequested extra actions, destructive actions, negated
operations, ordering and ambiguity. A mismatch is never silently corrected; it
leads to a clarification. This layer cannot prove arbitrary natural-language
intent - it is a strong deterministic filter, not a proof.

## 7. Safety policy (M6)

| Level | Meaning | Examples |
|---|---|---|
| ALLOW | Low-risk simulated action | open app, public search, battery/RAM, bounded volume, note creation |
| CONFIRM | Trusted approval required | file trash/rename/move/overwrite, app close, lock, shutdown, restart |
| BLOCK | Never permitted | unknown tools, arbitrary execution, policy override, traversal, unsafe URL schemes, semantically prohibited plans |

Rules enforced in code:

- Unknown capabilities are denied by default.
- BLOCK cannot be overridden by any confirmation.
- Every step is evaluated separately and revalidated before execution.
- All steps of a plan are scanned first: one BLOCK rejects the whole plan
  before any part is simulated.
- Fast paths use the same policy engine (proved by a test that makes
  `app.open` CONFIRM and observes an approval prompt).
- Model text can never change a decision.

## 8. Approval lifecycle

An approval binds: unique approval ID, task ID, action ID, registered tool,
canonical arguments hash, session ID, monotonic expiry (120 s default) and a
single-use flag. Outcomes: `APPROVED`, `DENIED`, `EXPIRED`, `CANCELLED`,
`INVALIDATED`. Consumption and cancellation share one lock, so a cancelled task
can never consume an approval afterwards. There is no always-allow option and
nothing is persisted.

All CONFIRM steps of a plan are approved **before** any step is simulated, so a
denial leaves the simulated environment untouched.

## 9. Execution and verification (M7)

`SimulatedExecutor` validates arguments again, runs the tool against
`SimulationState` (in-memory apps, battery, memory, volume, brightness, tabs,
virtual files, notes, power requests) and reports a `ToolResult` with
`simulation: true`.

`IndependentVerifier` re-reads the environment and compares it with the
requested arguments. Mutating verifiers ignore the executor's observation
entirely, so a tool that reports success without changing state is detected as
a verification failure. Verification failure is always a failure, never a
success.

## 10. Task state machine (M8)

States: `IDLE`, `INTERPRETING`, `PLANNING`, `VALIDATING`,
`WAITING_CLARIFICATION`, `WAITING_APPROVAL`, `SIMULATING`, `VERIFYING`,
`COMPLETED`, `PARTIAL`, `FAILED`, `BLOCKED`, `CANCELLED`, `EXPIRED`,
`UNKNOWN_OUTCOME`. Transitions are whitelisted (`VALID_TRANSITIONS`);
invalid transitions raise `InvalidTransitionError`.

Limits: 1 active task, 2 queued tasks, 1 local generation, 5 actions per plan,
1 planner repair, 120 s task deadline, no automatic retry of mutations.

Cancellation stops scheduling, invalidates approvals, cancels the planner
generation, drops stale events and preserves verified completed-step
information. A partial failure keeps verified results, records the failure,
skips dependants, and reports `PARTIAL` or `FAILED` - never full completion.

## 11. Desktop integration (M9)

Two modes: **Chat** (existing Phase 1 behaviour) and **Agent Preview**
(default: Chat). Agent Preview shows an unmistakable `SIMULATION ONLY` badge,
structured task cards in the transcript, a trusted approval dialog and the
activity panel. All inference/planning runs on worker threads; only the Tk main
thread touches widgets. Stop/Escape cancels the current work. There is no
real-execution toggle.

## 12. Explicit non-goals and Phase 3 extension points

Not implemented in Phase 2: real application launching, Windows automation,
browser automation, real file operations, input automation, shell execution,
shutdown/restart, registry changes, elevation, email, cloud AI, remote access,
voice, autostart, persistent conversation storage.

A future Phase 3 adapter can plug in **only** behind the existing boundary:
register a `ToolSpec` (with risk and verification), keep the same validator,
safety engine, approval binding and verifier, and add the real implementation
inside the executor. No model output may ever reach an OS handle directly, and
simulation tests alone never authorize real control.
