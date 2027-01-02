"""Opt-in Chromium development smoke; requires installed Playwright + Chromium and built web/dist."""
from __future__ import annotations

import json
import os
import secrets
import socket
import tempfile
import threading
import time
from pathlib import Path

import uvicorn
from playwright.sync_api import sync_playwright, expect
from sunday_v2.api import create_app
from sunday_v2.durable import DurableSimulationService

ROOT = Path(__file__).resolve().parents[1]
TOKEN = secrets.token_urlsafe(32)
checks = []


def record(name):
    checks.append(name)
    print("PASS", name, flush=True)


def main():
    with tempfile.TemporaryDirectory() as directory:
        service = DurableSimulationService(Path(directory) / "test.sqlite", owner_id="browser_test")
        app = create_app(TOKEN, service=service, web_root=ROOT / "web/dist")
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        base = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning", access_log=False))
        thread = threading.Thread(target=lambda: server.run(sockets=[sock]), daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 5
            while not server.started and time.monotonic() < deadline:
                time.sleep(.02)
            assert server.started
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get("SUNDAY_CHROMIUM"), args=["--no-sandbox"])
                context = browser.new_context(viewport={"width": 1440, "height": 900})
                page = context.new_page()
                errors, remote = [], []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.on("request", lambda req: remote.append(req.url) if not req.url.startswith(base + "/") else None)
                page.goto(base)
                expect(page.get_by_role("heading", name="Connect to SUNDAY")).to_be_visible()
                expect(page.get_by_role("button", name="Create preview")).to_be_disabled()
                expect(page.get_by_text("Simulation only", exact=True)).to_be_visible()
                record("Desktop shell, disconnected guard, simulation label")
                page.get_by_label("Development token").fill("wrong" * 10)
                page.get_by_role("button", name="Connect", exact=True).click()
                expect(page.get_by_role("status")).to_contain_text("token rejected")
                assert not service.list_tasks()
                record("Invalid bearer denied with no tasks")

                def connect(pg):
                    pg.get_by_label("Development token").fill(TOKEN)
                    pg.get_by_role("button", name="Connect", exact=True).click()
                    expect(pg.get_by_text("Service ready", exact=True)).to_be_visible()

                def preview(pg, command):
                    pg.get_by_label("Command", exact=True).fill(command)
                    pg.get_by_role("button", name="Create preview").click()

                connect(page)
                assert page.evaluate("localStorage.length + sessionStorage.length") == 0
                assert not context.cookies()
                record("Valid auth, no browser storage or cookies")
                preview(page, "restart my computer")
                expect(page.get_by_role("status")).to_contain_text("Unsupported")
                assert not service.list_tasks()
                record("Unsupported command refused without task")
                preview(page, "focus calculator")
                expect(page.get_by_role("heading", name="Focus Calculator")).to_be_visible()
                assert len(service.list_tasks()) == 1 and service.list_tasks()[0].state == "preview"
                record("Preview cannot execute automatically")
                page.get_by_role("button", name="Run simulation", exact=True).click()
                expect(page.get_by_text("Verified simulation receipt")).to_be_visible()
                assert service.list_tasks()[0].verified
                record("Explicit run produces verified simulation receipt")
                preview(page, "खुले ऐप दिखाओ")
                expect(page.get_by_role("heading", name="List open windows")).to_be_visible()
                page.get_by_role("button", name="Cancel preview", exact=True).click()
                expect(page.get_by_role("status")).to_contain_text("cancelled")
                assert service.list_tasks()[0].state == "cancelled"
                record("Hindi preview and cancellation verified")
                preview(page, "calculator par focus karo")
                expect(page.get_by_role("status")).to_contain_text("Preview ready")
                page.get_by_role("button", name="Pause & cancel pending").click()
                expect(page.get_by_role("status")).to_contain_text("1 pending preview(s) cancelled")
                expect(page.get_by_role("button", name="Create preview")).to_be_disabled()
                assert service.list_tasks()[0].state == "cancelled"
                page.get_by_role("button", name="Resume new previews").click()
                record("Hinglish preview, pause/cancel and resume")
                expect(page.get_by_role("button", name="Refresh")).to_be_enabled()
                page.reload()
                expect(page.get_by_role("heading", name="Connect to SUNDAY")).to_be_visible()
                expect(page.get_by_role("button", name="Create preview")).to_be_disabled()
                connect(page)
                assert page.locator(".task-row").count() == 3
                record("Reload signs out, re-authentication restores server history")
                context.set_offline(True)
                expect(page.get_by_role("status")).to_contain_text("Offline")
                expect(page.get_by_role("button", name="Create preview")).to_be_disabled()
                context.set_offline(False)
                expect(page.get_by_role("button", name="Refresh")).to_be_enabled()
                page.get_by_role("button", name="Refresh").click()
                expect(page.get_by_text("Service ready", exact=True)).to_be_visible()
                record("Offline controls disabled; reconnect refresh")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                expect(page.get_by_role("heading", name="Execution plan")).to_be_visible()
                if os.environ.get("SUNDAY_SCREENSHOT_DIR"):
                    page.screenshot(path=str(Path(os.environ["SUNDAY_SCREENSHOT_DIR"]) / "desktop.png"), full_page=True)
                record("Desktop viewport no horizontal overflow")
                mobile = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, device_scale_factor=1)
                mp = mobile.new_page()
                mp.on("pageerror", lambda err: errors.append(str(err)))
                mp.on("request", lambda req: remote.append(req.url) if not req.url.startswith(base + "/") else None)
                mp.goto(base)
                connect(mp)
                assert mp.evaluate("document.documentElement.scrollWidth <= innerWidth")
                preview(mp, "focus notepad")
                expect(mp.get_by_role("heading", name="Focus Notepad")).to_be_visible()
                mp.get_by_role("button", name="Run simulation").click()
                expect(mp.get_by_text("Verified simulation receipt")).to_be_visible()
                if os.environ.get("SUNDAY_SCREENSHOT_DIR"):
                    mp.screenshot(path=str(Path(os.environ["SUNDAY_SCREENSHOT_DIR"]) / "mobile.png"), full_page=True)
                record("Mobile viewport, preview and verified run")
                manifest = page.request.get(base + "/manifest.webmanifest").json()
                assert manifest["display"] == "standalone" and manifest["start_url"] == "/"
                page.wait_for_function("navigator.serviceWorker.controller !== null")
                assert page.evaluate("caches.keys().then(x=>x.length)") == 0
                record("Manifest/service worker active; no Cache Storage")
                assert not errors, errors
                assert not remote, remote
                record("No browser page errors or cross-origin requests")
                browser.close()
        finally:
            server.should_exit = True
            thread.join(5)
    print(json.dumps({"passed": len(checks), "checks": checks}))


if __name__ == "__main__":
    main()
