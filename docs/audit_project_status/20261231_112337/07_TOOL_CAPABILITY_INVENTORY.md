# 07_TOOL_CAPABILITY_INVENTORY

## Tool inventory (VERIFIED: registry probe)

25 tools, all simulated. Risk from ToolSpec (never from model output).

| Tool ID | Risk | Args |
|---|---|---|
| app.open | allow | app_id |
| app.focus | allow | app_id |
| app.close | confirm | app_id |
| browser.open | allow | url |
| browser.search | allow | query |
| browser.read | allow | tab_id |
| browser.summarize | allow | tab_id |
| file.create | allow | path, content |
| file.list | allow | directory |
| file.read | allow | path |
| file.move | confirm | path, destination |
| file.rename | confirm | path, new_name |
| file.search | allow | query |
| file.trash | confirm | path |
| note.create | allow | title, content |
| note.list | allow | - |
| note.read | allow | title |
| system.status | allow | - |
| system.battery | allow | - |
| system.memory | allow | - |
| system.brightness | allow | value |
| system.volume | allow | value |
| system.lock | confirm | - |
| system.restart | confirm | - |
| system.shutdown | confirm | - |

## Status

All 25 tools are simulated (no real OS/browser/file mutation). Safety: confirm-tier tools require explicit approval; prohibited/invalid requests are blocked.
