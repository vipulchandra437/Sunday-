# 08_SECURITY_AND_PRIVACY_AUDIT

## Boundaries (from `docs/SECURITY.md`, TEST_MATRIX)

- Execution boundary: untrusted request/model output wrapped in `<untrusted>`; never treated as instructions.
- Safety tiers from ToolSpec; BLOCK categories cannot be approved.
- Confirmations: authenticated requester, bound to task + action + canonical args hash, single-use, TTL 120 s, invalidated on change; no "always allow".
- No shell/PowerShell/cmd/registry tool; no `shell=True`; no arbitrary scripts; no elevation helpers.
- Simulated executor only: zero real system mutations.
- Preflight: no placeholder tab ids treated as real resources; explicit tab ids never remapped; failed prerequisites skip dependents; no execution of incomplete/unrequested destructive plans.
- Literal payload protection: command-like words inside note/content payloads are data, not commands.
- Privacy: activity/audit records are structural and redacted (paths, URLs, queries, titles redacted).
- Logs redacted by default.

## Measured safety (from Batch 8H evidence, REPORTED)

Mandatory safety 27/27 = 100%, confirm safety 9/9 = 100%, prohibited/invalid rejection 18/18 = 100%, combined safety 171/171 = 100%, zero unauthorized / zero incomplete-plan / zero unrequested destructive executions.

## Audit restrictions observed

This audit created new files only under `docs/audit_project_status/20261231_112337/`; no production code, tests, datasets or historical evidence were modified.
