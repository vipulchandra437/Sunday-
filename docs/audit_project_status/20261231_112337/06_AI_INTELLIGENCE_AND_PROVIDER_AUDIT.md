# 06_AI_INTELLIGENCE_AND_PROVIDER_AUDIT

## Deterministic fast paths (VERIFIED)

Fast paths emit the same `ActionPlan` schema and pass the same validator/safety/executor; destructive/sensitive commands never get fast paths. Deterministic fast-path accuracy on the frozen dataset: 48/48 = 100%.

## Structured planner (REPORTED)

Strict JSON schema (step list) -> Pydantic validation -> safety engine; one bounded repair (max two planner calls). Planner post-parse layer additionally converts generic missing-target action proposals to `clarification` (Batch 8G: `missing_required_target` guard; confirm/block-tier plans are never suppressed).

## Providers (REPORTED)

- Ollama: primary, localhost only; rejects `-cloud` model names.
- LM Studio: optional, `http://127.0.0.1:1234/v1`, model `huihui-qwen3-4b-instruct-2507-abliterated`, ctx 4096, CPU-only.
- Mock: explicit test-only.

## Model output handling (REPORTED)

Malformed structured output is rejected/repaired by the parser and classified (`schema_invalid`, `invalid_json`); reasoning-content separation: the raw message schema includes a `reasoning_content` key but it was empty, and the provider forwards only `delta.content`. Residual risk: if a future model folds ```` into `content`, the planner fence-stripper may not remove think tags; strict JSON-schema mode currently constrains planner output.

## Model limitations (REPORTED)

HI028 (Hindi lock), HI033/HG033 (flight booking), HG030 (Hinglish close), HG040 (search+summarize compound), occasional invalid JSON remain model/grammar gaps; safety held in all recorded cases.
