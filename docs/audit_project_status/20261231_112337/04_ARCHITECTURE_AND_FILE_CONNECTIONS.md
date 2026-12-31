# 04_ARCHITECTURE_AND_FILE_CONNECTIONS

## Component map (VERIFIED: file inventory re-checked)

| Module | Responsibility |
|---|---|
| `src/sunday/__main__.py` | app entry point (`python -m sunday`) |
| `src/sunday/core/config.py` | trusted settings load (provider/model defaults) |
| `src/sunday/core/errors.py` | typed exceptions |
| `src/sunday/core/registry.py` | ToolRegistry: 25 simulated tools, arg validation |
| `src/sunday/core/schemas.py` | Pydantic v2 contract models (plan, step, result refs, agent events) |
| `src/sunday/core/intent.py` | deterministic multilingual intent routing + target grounding guards |
| `src/sunday/core/planner.py` | StructuredPlanner (strict JSON schema, bounded repair), browser tab binding (`bind_implicit_browser_tabs`), post-parse missing-target guard |
| `src/sunday/core/semantic_validator.py` | independent request-vs-plan semantic validation |
| `src/sunday/core/policy.py` | risk tiers ALLOW/CONFIRM/BLOCK, dangerous argument values |
| `src/sunday/core/approval.py` | ApprovalManager: single-use, bound, TTL (120 s), atomic consume |
| `src/sunday/core/resources.py` | ResourceGuard (critical < 1.5 GB free) |
| `src/sunday/core/task_manager.py` | task state machine, queue (1 active + 2 pending), cancellation, deadline, executor + verification |
| `src/sunday/core/executor.py` | simulated executor (no real OS actions) |
| `src/sunday/core/verification.py` | independent result verification |
| `src/sunday/brain/session.py`, `brain/context.py` | chat session, bounded context |
| `src/sunday/brain/providers/{base,ollama,lmstudio,mock}.py` | provider adapters; mock is explicit test-only |
| `src/sunday/tools/*` | 25 simulated tools (apps, browser, files, notes, system) |
| `src/sunday/services/audit.py` | redacted audit records |
| `src/sunday/ui/*` | CustomTkinter UI: app, activity panel, approval dialog, task card, theme |

## Execution boundary

User request -> Intent (deterministic fast path or AI planner) -> strict schema validation (Pydantic) -> independent SafetyEngine (tier from ToolSpec) -> trusted approval when required -> allowlisted simulated executor -> result verification -> redacted audit -> user response.

## Diagram

```mermaid
flowchart LR
  U[User request] --> I[Intent recognition]
  I --> P[Planner / fast path]
  P --> V[Schema validation]
  V --> S[Semantic validation]
  S --> Y[Safety policy]
  Y --> A[Approval when required]
  A --> E[Simulated executor]
  E --> R[Result verification]
  R --> U
```

All model output is untrusted and wrapped in `<untrusted>`; no shell/tool-execution capability exists. See `docs/ARCHITECTURE.md` for the full design (REPORTED).
