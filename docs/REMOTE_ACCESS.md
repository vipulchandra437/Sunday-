# SUNDAY — Secure Remote Access Design (Phase 0.1, M6)

> **Status: DESIGN_ONLY.** Nothing in this document is implemented. No tunnel, server,
> firewall rule, port forward, account or pairing exists. Remote access stays disabled
> (`SUNDAY_REMOTE_ENABLED=false`) until its own phase (P9) passes security gates.

## 1. Principle

The Windows agent is always the authority. Remote access is only a way for the user's
phone/browser to *reach* SUNDAY's local dashboard and submit tasks. The local agent
authenticates the requester, enforces the same schema + safety engine + confirmation rules
as local input, executes locally, verifies locally, and returns the verified result.
A remote client or cloud relay can never execute OS commands, approve its own actions,
or override a BLOCK rule.

**Ollama (11434) and LM Studio (1234) are never exposed** - not to the internet, not to
the tailnet, not to the dashboard. Only SUNDAY's own authenticated dashboard endpoint is
reachable.

## 2. Connectivity options evaluated

| Option | Security | Setup complexity | Mobile support | Cost | Maintenance | Exposure |
|---|---|---|---|---|---|---|
| **1. Private mesh VPN - Tailscale** (WireGuard-based) | High: WireGuard end-to-end encryption, identity-based device auth, ACLs; only devices in the user's tailnet can reach the laptop; no inbound ports opened | Low-medium: install Tailscale on laptop + phone, sign in both; optional `tailscale serve` for HTTPS on the tailnet | High: iOS/Android apps + any browser on a tailnet device | Free personal tier historically; **current plan limits: UNKNOWN** (verify at tailscale.com/pricing) | Low: managed coordination; optional self-hosted Headscale later | Private tailnet only; attack surface = SUNDAY dashboard + Tailscale daemon |
| **2. Authenticated outbound tunnel** (e.g. Cloudflare Tunnel + Access) | Medium-high: no inbound ports, laptop dials out; security depends on tunnel provider + Access policy + SUNDAY's own auth. A misconfigured public hostname exposes the dashboard to the internet | Medium: account, domain, tunnel connector, Access policy | High: any browser | Free tiers historically exist; a custom domain may cost money (**UNKNOWN**, verify) | Medium: provider config, connector updates, domain/DNS | Public hostname gated by Access + SUNDAY auth |
| **3. Outbound HTTPS/WSS agent → own cloud service** | High if built correctly (TLS, device keys, OIDC, signed task envelopes) but largest custom attack surface; cloud must hold only task metadata, never OS privileges | High: deploy backend, accounts, pairing, queue, revocation, monitoring | High: PWA + push notifications | Free-tier hosting may work but limits/eligibility **UNKNOWN**; risk of paid dependency | High: you own the backend, database, uptime, security patches | Public cloud endpoint; laptop makes outbound connection only |

### Recommendation
**Option 1 (private networking via Tailscale) for the first personal-use version**, with
SUNDAY's own device pairing and request authentication layered on top (defense in depth).
Reasons: smallest attack surface, no public exposure of the laptop, no cloud backend to
build or maintain, works from a phone on mobile data, and no mandatory recurring cost
(verify the current free-plan limits at that time). If Tailscale's terms or availability
change, Option 2 is the fallback. Option 3 is only for a future multi-user/product stage.

Hard rules for any option:
- Never expose Ollama or LM Studio; never forward their ports; never bind them to `0.0.0.0`.
- The dashboard binds to `127.0.0.1` by default; in remote phase it may bind only to the
  private tailnet interface (or be published via `tailscale serve` on the tailnet only).
- Remote access is OFF by default and must be explicitly enabled on the laptop.
- No firewall ports are opened; no UPnP; no router port forwarding.
- No custom cryptography: use WireGuard/TLS 1.3, OAuth 2.1/OIDC + PKCE, Ed25519/ES256
  device keys, standard token formats (JWT/JWS) and vetted libraries only.

## 3. Authentication, pairing and authorization

### 3.1 Device pairing (first use)
1. User opens SUNDAY desktop → Settings → Remote Access → "Pair a device". Desktop shows a
   one-time pairing code (8 digits, TTL 5 minutes, single use) and a QR/link for the tailnet URL.
2. Phone opens the dashboard on the tailnet, signs in through the identity layer (tailnet
   identity / OIDC with PKCE), enters the pairing code, and generates a **device key pair**
   (Ed25519/ES256) in platform secure storage (WebCrypto non-extractable key / Secure Enclave / Keystore).
3. Desktop stores: `device_id` (random UUID), device public key, device name, OS, paired_at,
   scopes (e.g. `chat`, `view_status`, `submit_tasks`), status (`active`/`revoked`).
4. Every request from the device is signed with the device key (e.g. HTTP Message Signatures
   or a short-lived JWS) over TLS; the desktop verifies signature + device status + scope.
5. Refresh/access tokens: short-lived access token (≤ 15 min) bound to the device key;
   refresh requires a signed request; idle sessions expire.

### 3.2 Revocation
- Settings → Remote Access → Devices lists every paired device with last seen time.
- "Revoke" marks the device revoked immediately in the local trusted store; every request
  checks revocation locally before validation. Revoking also drops its active WebSocket.
- Lost phone: revoke device (and remove it from the tailnet as a second step).
- Pairing codes can be invalidated; all devices can be revoked at once ("Disconnect all").

### 3.3 Access control
- Scoped permissions per device: view status, chat, submit tasks, view history, approve
  low-risk confirmations. Default new device: `view_status`, `chat`, `submit_tasks`.
- The local desktop user can always pause remote access, revoke devices, and press the
  emergency stop. Remote access is never a path to elevation, shell or blocked actions.
- **Sensitive actions (CONFIRM tier flagged `sensitive_remote`) always require trusted local
  approval on the laptop screen**, regardless of device scope. The phone can see that a task
  is WAITING_APPROVAL but cannot approve it.
- Remote clients cannot change security settings, add/remove tools, or expand permissions.

## 4. Task lifecycle

```
RECEIVED -> VALIDATING -> (WAITING_APPROVAL) -> EXECUTING -> VERIFYING -> COMPLETED
                 |               |                  |             |
                 v               v                  v             v
              BLOCKED        CANCELLED/EXPIRED   FAILED      UNKNOWN_OUTCOME
```

| State | Meaning |
|---|---|
| `RECEIVED` | Task envelope accepted from an authenticated, active device; persisted with unique ID |
| `VALIDATING` | Schema, typed arguments, tool allowlist, expiry, revocation, duplicate check |
| `WAITING_APPROVAL` | CONFIRM-tier action waiting for the required approver (local, or remote only for non-sensitive cases) |
| `EXECUTING` | Allowlisted executor is running the action (at most one remote task executes at a time) |
| `VERIFYING` | Post-condition check by the local verifier |
| `COMPLETED` | Executed **and** verified; result + evidence stored |
| `FAILED` | Executed or attempted, verification failed or tool error; reason recorded |
| `BLOCKED` | Rejected by safety engine (never executable) |
| `CANCELLED` | Cancelled by user, emergency stop, or approver |
| `EXPIRED` | Not started before `expires_at`; never executes later |
| `UNKNOWN_OUTCOME` | Connection or process loss after a mutation may have begun; **never auto-retried**; user must inspect |

### Task record (required fields)
`task_id` (UUIDv7/ULID), `authenticated_requester` (user identity + device_id), `device_identity`
(laptop id), `created_at`, `expires_at`, `mode` (LOCAL_ONLY/CLOUD_ONLY/HYBRID), `tool`,
`arguments` (canonical JSON), `source` (fast_path/model/remote), `state` + timestamped
transition history, `approval` (approver, where, when, hash of canonical action), `result`
(typed output), `verification` (verified bool + evidence), `error_code`, `idempotency_key`.

### Rules
- Unique task ID per submission; idempotency key prevents duplicate execution when a client
  retries the same request (the second attempt returns the first task's state, never re-runs).
- Expiry is checked at submission **and again immediately before execution**. Expired tasks
  are marked `EXPIRED` and never run after reconnect.
- Revocation is checked on every request and before execution.
- A cloud or remote client can never approve its own action.
- If the connection drops after EXECUTING began, the task becomes `UNKNOWN_OUTCOME`; the
  agent never automatically repeats a mutation. Read-only actions may be retried safely.
- Bounded queue: max pending tasks (proposal: 10) and max concurrent executions (1);
  overflow rejected with `BUSY`. Rate limits per device (proposal: 10 task submissions/min,
  60 reads/min). Task default expiry 10 minutes (shorter for sensitive actions).
- Remote can only use tools whose spec is marked `remote_allowed=true`; BLOCK categories are
  excluded structurally (no such tools exist).

## 5. Device availability — expected behaviour

| Situation | Remote dashboard | Task behaviour |
|---|---|---|
| Laptop online, unlocked, SUNDAY running | Reachable | Normal flow |
| Laptop online but Windows locked | Reachable only if SUNDAY is running in the user session and allowed to serve while locked; sensitive approvals impossible | Allow-tier tasks may run if policy allows; CONFIRM tasks wait/expire |
| Laptop sleeping | Unreachable (timeout) | Nothing executes; queued tasks expire unless re-validated |
| Laptop powered off | Unreachable | Nothing executes |
| No user logged in | Unreachable (SUNDAY is a user-session app, not a Windows service) | Nothing executes |
| Internet / tailnet down on laptop | Remote unreachable | Local SUNDAY (LOCAL_ONLY) keeps working; no cloud dependency |
| Ollama/LM Studio unavailable | Dashboard reachable; device status shows inference offline | Fast-path allow-tier tasks may still run; LLM tasks fail with `INFERENCE_UNAVAILABLE`; no silent cloud fallback |
| Cloud AI unavailable | Dashboard reachable | Local inference unaffected; cloud-routed tasks fail clearly, no paid fallback |
| Cloud relay up, laptop offline (Option 3) | Dashboard shows **"laptop offline"** | Cloud availability is never reported as laptop availability; no task is queued for execution unless policy allows and it is re-validated on reconnect |

## 6. Visibility and emergency controls
- Desktop shows a persistent remote status indicator (off / listening / N connected devices) and recent remote tasks.
- Phone shows connection status, task states, pending approvals, activity log (redacted), emergency stop button.
- Local emergency stop always wins: cancels executing and queued remote tasks, denies pending approvals, closes remote sessions (optionally pauses remote access until manually re-enabled). No silent resume.
- Device revocation and audit history are visible in Settings.

## 7. Threat model additions (remote)

| Threat | Control |
|---|---|
| Unpaired device submits commands | Pairing code + device key required; unknown device rejected at auth layer |
| Stolen/replayed request | Short-lived signed tokens, nonce + timestamp window, idempotency keys, TLS |
| Revoked device keeps access | Local revocation check on every request and before execution; WebSocket dropped on revoke |
| Cloud/relay tries to approve or escalate | Cloud has no approval authority; local trusted approval for sensitive actions; no elevation/shell tools exist |
| Expired task runs after reconnect | Expiry checked at receipt and right before execution; state machine forbids stale transitions |
| Duplicate task repeats a mutation | Unique task ID + idempotency key + single executing slot; no auto-retry of mutations |
| Queue flooding / brute force | Rate limits, bounded queue, task expiry, pairing code TTL + attempt limit |
| Inference APIs exposed | Ollama/LM Studio remain bound to 127.0.0.1; never proxied by the dashboard |
| Local network attacker | No ports opened; private tailnet/WireGuard or outbound-only tunnel; TLS required |

## 8. Phase gates for actually enabling remote access (P9, future)

1. Threat model review and security tests (unpaired, revoked, replay, expired, duplicate, rate limit, sensitive-approval-locally-only, remote disabled by default).
2. Pairing + revocation implemented and tested on the real phone and laptop.
3. Dashboard bound to loopback/tailnet only; verified Ollama/LM Studio are not reachable from the phone.
4. Emergency stop verified to cancel remote work and close sessions.
5. Audit log verified redacted.
Only then may `SUNDAY_REMOTE_ENABLED` be turned on by the user.
