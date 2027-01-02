# V2-3 — Vercel deployment probe (hosting only)
2027-01-02 IST. Owner supplied Vercel build log: clone branch main, commit 0bdf2ab;
PYTHON_ENTRYPOINT_NOT_FOUND with a test module as a suggested entrypoint. This is a legacy
desktop project build, not the isolated V2 backend. Do not use the test module as an app.
Verified main 0bdf2abedef8ea11d03d716264688eb2224e87f5 and V2 base
47be83142eebc8214077306422ecd647b6a14c7b; all 47 existing V2 blobs match GitHub.
Rechecked AGENTS, phase status/progress, decisions, security, closure issues and V2 evidence.

## Fix
Added explicit Vercel Python entrypoint `app:app` in v2/pyproject.toml and a genuine small
FastAPI hosting probe at v2/app.py. GET / and /health respond without any secrets, auth
or external request. Both identify this as deployment-check-only, cloud AI/database not
activated, no connected device. It exposes neither the developer simulation API nor the
existing Render smoke routes, even if existing activation flags are present. No changes to
Render sandbox implementation, dependencies, database, or legacy main. This deliberately
does not claim to deploy the full assistant. Vercel serverless runtime and hosted security
must be verified before any live smoke adapter/activation.

Official references checked 2027-01-02:
- https://vercel.com/docs/functions/runtimes/python#python-entrypoints
- https://vercel.com/docs/frameworks/backend/fastapi
- https://vercel.com/docs/project-configuration/project-settings
- https://vercel.com/docs/deployments
- https://vercel.com/changelog/manually-create-deployments-by-commit-or-branch-in-the-dashboard

## Owner dashboard steps
1. Confirm Vercel Hobby plan and free usage. Use an isolated test project.
2. Settings > Build and Deployment: root directory `v2`; framework FastAPI if shown
   (otherwise default Python detection). Disable custom build/install/output overrides.
   Python 3.12 follows pyproject. Do not copy Render commands. Keep secrets out of this
   hosting-only probe; it does not require any. Keep deployment protection in place.
3. Save. Deployments > three-dot menu > Create Deployment, select branch
   `sunday-v2-clean-start` or the reviewed probe commit, not `main`. If production
   branch tracking is needed for this dedicated test project, Settings > Environments >
   Production > Branch Tracking: choose `sunday-v2-clean-start`. Do not change GitHub
   default branch or promote unknown builds. Prefer manually reviewed deployments.
4. Verify build log shows the V2 branch/commit and successful build. Visit deployment
   URL and /health; expected mode deployment-check-only, backend responding, cloud AI,
   database, device and live account verified flags false. Unexpected output is not PASS.
5. Send public test URL and non-secret status/logs. Negative checks for absent /session,
   /smoke, /tasks and /openapi.json precede any future live activation.

## Verification
- Four new local tests passed: explicit entrypoint, loading with empty env, accurate
  health/status page/security headers, and absent sensitive routes under activation flags.
- Full 86 Python tests passed 3 times (3.013 / 2.738 / 2.693 s), no failures/errors/skips.
- pip check PASS, existing Starlette compatibility warning persists.
- Actual Vercel packaging/build, account plan, deployment and public health NOT RUN.
  No browser access, dependency install, credential transfer, inference, or real device.
- V2-3 live acceptance BLOCKED. Original Phase 2 CONDITIONAL, Phase 3 not authorized.
  V2-4 not started. A future separately reviewed Vercel smoke adapter must enforce
  canonical origin, serverless distributed admission and auth limits, durable Supabase
  state, explicit free account/consent and synthetic-only safety; no auto-activation.
  The prior Render runbook is not the Vercel deployment command.
