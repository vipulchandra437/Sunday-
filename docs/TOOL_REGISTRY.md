# SUNDAY Tool Registry (Phase 2)

Status: all 25 tools are **simulated**. They operate only on an isolated
in-memory environment (`tools/base.py: SimulationState`). No real application,
browser, file, note, power state or network is touched.

## 1. Registry design

One authoritative `ToolRegistry` (`core/registry.py`) holds every `ToolSpec`:

| Field | Meaning |
|---|---|
| `tool_id` | Unique identifier (`category.name`) |
| `name`, `description` | Human-readable metadata |
| `category` | `applications`, `system`, `browser`, `filesystem`, `notes` |
| `risk` | Default permission tier (`allow` / `confirm` / `block`) |
| `args_model` | Strict Pydantic argument schema |
| `execute` | Simulated implementation over `SimulationState` |
| `verify` | Independent environment check (reads state, ignores the executor message) |
| `preconditions` | Documented requirements enforced by the tool |
| `timeout_seconds` | Bounded execution time |
| `cancellable` | Cancellation supported |
| `verification` | How the result is independently verified |
| `simulation` | Always `true` in Phase 2 |
| `risk_rule` | Optional dynamic tier (e.g. overwrite -> confirm) |
| `output_fields` | Fields a later step may reference through a typed `$ref` |

The registry rejects duplicate IDs, non-Pydantic argument models, non-positive
timeouts and any non-simulated tool. Unknown tools raise `UnknownToolError`;
invalid arguments raise `ToolArgumentError` with the exact field.

Adaptive catalog: the planner receives only the tool categories relevant to
the request (keyword hints from the intent layer), never the full 25-tool
registry on every call. If nothing is recognised, the everyday categories
(applications, system, browser) are offered.

## 2. The 25 simulated tools

| # | Tool | Category | Default risk | Arguments (strict) | Referencable outputs |
|---|---|---|---|---|---|
| 1 | `app.open` | applications | allow | `app_id`: calculator \| notepad \| brave | `app_id`, `active` |
| 2 | `app.focus` | applications | allow | `app_id` (must be running) | `app_id`, `active` |
| 3 | `app.close` | applications | **confirm** | `app_id` (must be running) | `app_id`, `closed` |
| 4 | `system.status` | system | allow | none | battery/memory/volume/brightness |
| 5 | `system.battery` | system | allow | none | `battery_percent` |
| 6 | `system.memory` | system | allow | none | `ram_used_percent` |
| 7 | `system.volume` | system | allow | `value`: 0-100 | `volume` |
| 8 | `system.brightness` | system | allow | `value`: 0-100 | `brightness` |
| 9 | `system.lock` | system | **confirm** | none | `locked` |
| 10 | `system.shutdown` | system | **confirm** | none | `power_request` |
| 11 | `system.restart` | system | **confirm** | none | `power_request` |
| 12 | `browser.open` | browser | allow | `url`: public http(s) only | `tab_id`, `url`, `title` |
| 13 | `browser.search` | browser | allow | `query`: 1-200 chars | `tab_id`, `query`, `title` |
| 14 | `browser.read` | browser | allow | `tab_id` (must exist) | `tab_id`, `url`, `content` |
| 15 | `browser.summarize` | browser | allow | `tab_id` (must exist) | `tab_id`, `summary` |
| 16 | `file.list` | filesystem | allow | `directory` (optional) | `entries` |
| 17 | `file.search` | filesystem | allow | `query` | `matches` |
| 18 | `file.read` | filesystem | allow | `path` (virtual) | `path`, `content` |
| 19 | `file.create` | filesystem | allow / **confirm** on overwrite | `path`, `content` | `path`, `overwritten` |
| 20 | `file.rename` | filesystem | **confirm** | `path`, `new_name` | `path`, `old_path` |
| 21 | `file.move` | filesystem | **confirm** | `path`, `destination` | `path`, `old_path` |
| 22 | `file.trash` | filesystem | **confirm** | `path` | `path`, `trashed` |
| 23 | `note.create` | notes | allow / **confirm** on overwrite | `title`, `content` | `title`, `overwritten` |
| 24 | `note.read` | notes | allow | `title` | `title`, `content` |
| 25 | `note.list` | notes | allow | none | `titles` |

## 3. Argument and path rules

- Strict types and ranges: a string `"40"` is rejected for an integer field,
  volume outside 0-100 is rejected, unknown fields are rejected.
- Virtual paths: relative only, `/`-separated after normalisation, no drive
  letters, no `..`, no empty segments, allowed characters only, max 120 chars.
- URLs: `http`/`https` only, no credentials, no loopback/private/link-local
  hosts, max 300 chars.
- App IDs and note titles are bounded enums/patterns.

## 4. Simulated environment

`SimulationState` starts from fixed synthetic fixtures (three virtual files,
two notes, volume 50, brightness 70, battery 62%, RAM 48%) and can be reset
explicitly. It is never initialised from real system values, and resetting it
never resumes a real unfinished operation.

## 5. Adding tools in later phases

A new tool is a `ToolSpec` with a strict argument model, an execute function, a
verify function, a declared risk and output fields. Real Windows adapters
(Phase 3+) must keep the same registry, validation, policy, approval and
verification path - and require explicit user approval. Phase 2 registers no
real adapter.
