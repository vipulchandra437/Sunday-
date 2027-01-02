# V2-3 secure hosted smoke candidate (not deployed)
Date: 2027-01-02 IST. Owner reported Groq key, Supabase free project, URL and publishable
key ready, and authorized secure integration preparation. No credential received, hosted account
inspected, live request, migration applied remotely, or deployment performed.

## Scope
This is a distinct test application, NOT the existing developer-token app and not a general AI
assistant. Owner-only password sign-in with Supabase Auth, access token in browser tab memory,
server-side user lookup per smoke, explicit consent to one of three fixed synthetic greetings
(EN/HI/Hinglish), one Groq model, structured response, no tools, no arbitrary prompt, no memory write,
no Windows adapter. No refresh token given to browser. Sign-out clears local tab only, not global
token revocation. During a pending test it aborts the browser wait and ignores late results;
a dispatched request may still finish and consume quota. Actual browser compatibility unverified. Supabase's actual token expiry/revocation and password policy must be checked.
No production auth, multi-user, task engine hosting, actual cloud memory UI or streaming claims.

## Preconditions — owner + independent service verification
- Confirm Groq organization is actually on Free, selected GPT-OSS 20B allowed on Free, no paid
  route/payment; inspect limits and data controls (ZDR where applicable). Confirm Supabase
  project Free, dedicated sandbox, and Render instance Free. These are account-specific checks,
  not inferred from documentation or user-reported key availability. No paid plan/add-on or
  payment information. Pause if limits/terms/eligibility cannot be verified.
- Explicit permission to create test identity, apply SQL to this dedicated project, deploy
  isolated sandbox, and send one fixed synthetic greeting. Owner enters keys only in secure
  Render environment fields; never in chat/GitHub/screenshots. No personal chat sent to Groq.
- Review PR and verify dependency/security/host configuration; no merge required for sandbox
  branch. Prior browser and original independent/manual acceptance remain blocked.

## Supabase setup (after explicit approval)
1. In the dedicated free project, disable public signup and create a dedicated sandbox user
   through Authentication > Users. Set strong unique password; never share it here. Record
   user UUID and email (server config, entered privately), verify account can sign in.
2. In SQL editor run reviewed `v2/migrations/001_sunday_preferences.sql` then
   `v2/migrations/002_sunday_smoke_admission.sql`; migration 002 initially leaves owner NULL
   and refuses EVERY reservation. Do not run on existing production database. Neither script
   drops data; if objects already exist, stop and inspect rather than rerun or overwrite.
3. Verify hosted SQL policies and actual authenticated access with two test identities plus
   anon: own preferences only, other owner denied, direct private ledger access denied,
   RPC owner disabled for everyone. Test actual JWT/expired token and unknown errors.
4. Keep quota disabled until sandbox configuration/owner review and hosted checks. Only when
   explicitly authorized, operator can run the following after replacing OWNER_UUID with the
   actual dedicated auth user's UUID. Do not reset counters or grant table access:
   ```sql
   update sunday_private.smoke_admission
   set owner_id = 'OWNER_UUID'::uuid
   where singleton and owner_id is null and lifetime_count = 0;
   ```
   Verify exactly one row. To disable, operator may set owner_id=NULL (does not refund count).
   Owner deletion removes ledger row and future calls fail closed. No app reset function.
   Do not change fixed limits to evade free quotas.

## Render setup candidate (after explicit approval, not now)
Create a free Web Service connected to repository vipulchandra437/Sunday-, branch
sunday-v2-clean-start, root repository (not legacy service). Disable auto-deploy to avoid
unreviewed code release. Candidate build `pip install ./v2`; start
`uvicorn sunday_v2.hosted_smoke:create_sandbox_from_env --factory --host 0.0.0.0 --port $PORT --no-access-log`.
Never start `sunday_v2.api:create_app_from_env` on public host. Choose health path /health
(liveness only, not proof of free account/provider/readiness). Check installed versions and logs
for no credential content; before real use pin/review resolved runtime dependencies.
After the service origin is known, enter these values privately under service Environment:

| Name | Value |
|---|---|
| SUPABASE_URL | https://<project-ref>.supabase.co |
| SUPABASE_PUBLISHABLE_KEY | sb_publishable_... (never service/secret role) |
| SUNDAY_OWNER_ID | Dedicated Supabase test user's UUID |
| SUNDAY_OWNER_EMAIL | Dedicated test user's email |
| GROQ_API_KEY | Groq Free key (no paid route) |
| SUNDAY_ORIGIN | Exact https://<service>.onrender.com URL, no trailing slash |
| SUNDAY_FREE_PLAN_CONFIRMED | yes ONLY after verification of all plans and no paid fallback |
| SUNDAY_SYNTHETIC_SMOKE_APPROVED | yes ONLY after explicit synthetic smoke approval |

No secrets in repo, terminal transcripts, or screenshots. The last two flags are operator
attestations, not a provider billing proof. Runtime refuses missing flags, origin, owner or
credentials; no automatic external calls at startup. The DB owner remains disabled until checks.

## First live smoke sequence
- Check public shell, health, absent dev routes, no secret values in delivered assets; test
  anonymous, wrong user and wrong origin blocked, UI sign-in and sign-out with live credentials.
- Verify hosted quota RPC false when owner NULL. Then explicitly authorize ownership as above
  and run exactly one synthetic greeting (the browser requires consent); measure total time,
  provider outcome and ledger count. Confirm no unauthorized calls. Each attempt reserves before
  dispatch: 60-second minimum gap, 5/day UTC, 10 lifetime; false, timeout, malformed, 429 or other
  failure never retry/refund automatically. No arbitrary input. Disable owner after test as
  needed; rotate key if exposed. Actual free-plan accounting and all live response checks remain
  unexecuted. Do not advertise production-ready public assistant or advance real Windows control.

Ingress and sign-out hardening: see [verification](V2_3_HARDENING_VERIFICATION.md).
Before the live test, additionally check duplicate/oversized/malformed bodies and late response
handling on the actual approved host/browser. Do not dispatch live inference for negative tests.
