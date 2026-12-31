# 09_TASK_LIFECYCLE_AND_CONCURRENCY

## Task state machine (VERIFIED: tests present)

States: planned, waiting_approval, executing, completed, failed, cancelled, expired, blocked, waiting_clarification, unknown_outcome.

## Bounded queue

1 active + 2 pending; new tasks wait. (VERIFIED: tests)

## Cancellation

- Cancel during planning: task cancelled, no partial execution.
- Cancel during approval: dialog closes, nothing executes.
- Cancel invalidates pending approval.

## Deadline / expiry

- Approval TTL: 120 s (observed 114.5 s remaining at check); approve after expiry -> expired, 0 executed.
- Task deadline enforcement preserved.

## Partial failure

- Failed prerequisite skips dependents; no retry of failed mutations; uncertain outcomes are `UNKNOWN_OUTCOME`, never reported as success.

## In-flight concurrency (REPORTED)

Atomic approval consume race handling exists (tests). No formal concurrency proof under real mutation (Phase 2 is simulation only).

## Late results

Late results cannot revive finished tasks.
