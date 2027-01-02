import os
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from sunday_v2.api import create_app, create_app_from_env
from sunday_v2.durable import DurableSimulationService, StorageUnavailable
from sunday_v2.simulation import CapacityExceeded, InvalidState, UnknownTask, UnsupportedCommand


class DurableTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "simulation.sqlite3"
        self.now = 1000.0
        self.service = self.reopen()

    def reopen(self, **kwargs):
        return DurableSimulationService(self.path, owner_id="test_owner", clock=lambda: self.now, **kwargs)

    def inspect_state(self):
        with sqlite3.connect(self.path) as c:
            return c.execute("SELECT focused,dispatch_count FROM fixture").fetchone()

    def inspect_events(self, task):
        with sqlite3.connect(self.path) as c:
            return [r[0] for r in c.execute(
                "SELECT kind FROM events WHERE task_id=? ORDER BY event_id", (task,)
            )]

    def test_schema_and_wal(self):
        with sqlite3.connect(self.path) as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(c.execute("PRAGMA journal_mode").fetchone()[0], "wal")

    def test_preview_and_receipt_survive_restart(self):
        task = self.service.preview("focus calculator").task_id
        self.assertEqual(self.reopen().status(task).state, "preview")
        result = self.reopen().execute(task)
        self.assertTrue(result.verified)
        self.assertEqual(result.result, {"focused": "Calculator"})
        self.assertEqual(self.reopen().execute(task), result)
        self.assertEqual(self.inspect_state(), ("Calculator", 1))
        self.assertEqual(self.inspect_events(task), ["preview", "completed"])

    def test_list_tasks_recovery_and_no_raw_command(self):
        first = self.service.preview("  FOCUS   CALCULATOR ").task_id
        self.now += 1
        second = self.service.preview("show open windows").task_id
        self.assertEqual([v.task_id for v in self.reopen().list_tasks()], [second, first])
        with sqlite3.connect(self.path) as c:
            columns = [row[1] for row in c.execute("PRAGMA table_info(tasks)")]
            self.assertNotIn("command", columns)
            self.assertNotIn("token", columns)
        r = self.reopen().execute(second)
        self.assertEqual(r.result, {"apps": ["Calculator", "Notepad"]})

    def test_receipts_do_not_mutate(self):
        task = self.service.preview("list open apps").task_id
        result = self.service.execute(task)
        result.result["apps"].append("fake")
        self.assertEqual(self.reopen().status(task).result, {"apps": ["Calculator", "Notepad"]})

    def test_cancel_persists(self):
        task = self.service.preview("focus notepad").task_id
        self.assertEqual(self.reopen().cancel(task).state, "cancelled")
        with self.assertRaises(InvalidState):
            self.reopen().execute(task)
        self.assertEqual(self.inspect_state(), (None, 0))
        self.assertEqual(self.inspect_events(task), ["preview", "cancelled"])

    def test_expiry_across_restart(self):
        task = self.service.preview("focus notepad").task_id
        self.now = 1120
        with self.assertRaises(InvalidState):
            self.reopen().execute(task)
        self.assertEqual(self.inspect_events(task), ["preview", "expired"])
        self.assertEqual(self.reopen().status(task).state, "expired")
        self.assertEqual(self.inspect_state(), (None, 0))

    def test_clock_rollback_expires_old_preview_and_refuses_new(self):
        task = self.service.preview("focus notepad").task_id
        self.now = 999
        with self.assertRaises(InvalidState):
            self.reopen().preview("focus calculator")
        self.assertEqual(self.inspect_events(task), ["preview", "expired"])
        with self.assertRaises(InvalidState):
            self.reopen().execute(task)
        self.assertEqual(self.inspect_state(), (None, 0))

    def test_two_connections_concurrent_execute_once(self):
        task = self.service.preview("focus calculator").task_id
        other = self.reopen()
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda i: (self.service if i%2 else other).execute(task), range(32)))
        self.assertTrue(all(result.verified for result in results))
        self.assertEqual(self.inspect_state(), ("Calculator", 1))
        self.assertEqual(self.inspect_events(task), ["preview", "completed"])

    def test_cancel_execute_race_is_serialized(self):
        other = self.reopen()
        for _ in range(20):
            before = self.inspect_state()[1]
            task = self.service.preview("focus calculator").task_id
            def race(fn):
                try:
                    return fn(task).state
                except InvalidState:
                    return "conflict"
            with ThreadPoolExecutor(max_workers=2) as pool:
                a = pool.submit(race, self.service.execute)
                b = pool.submit(race, other.cancel)
                self.assertEqual({a.result(), b.result()},
                                 {self.reopen().status(task).state, "conflict"})
            final = self.reopen().status(task)
            self.assertIn(final.state, ("completed", "cancelled"))
            self.assertEqual(self.inspect_state()[1]-before, int(final.state=="completed"))
            self.assertEqual(len(self.inspect_events(task)), 2)

    def test_verify_failure_rolls_back_fixture_and_persists_failure(self):
        task = self.service.preview("focus notepad").task_id
        with patch.object(self.service, "_verify", return_value=False):
            result = self.service.execute(task)
        self.assertEqual(result.state, "failed")
        self.assertFalse(result.verified)
        self.assertIsNone(result.result)
        self.assertEqual(self.inspect_state(), (None, 0))
        self.assertEqual(self.inspect_events(task), ["preview", "failed"])
        with self.assertRaises(InvalidState):
            self.reopen().execute(task)

    def test_dispatch_exception_rolls_back(self):
        task = self.service.preview("focus notepad").task_id
        original = self.service._dispatch
        def failing_dispatch(c, plan):
            original(c, plan)
            raise RuntimeError("injected exception")
        with patch.object(self.service, "_dispatch", side_effect=failing_dispatch):
            self.assertEqual(self.service.execute(task).state, "failed")
        self.assertEqual(self.inspect_state(), (None, 0))

    def test_real_process_exit_before_commit_rolls_back(self):
        task = self.service.preview("focus calculator").task_id
        script = """
import os, sys
from sunday_v2.durable import DurableSimulationService
s=DurableSimulationService(sys.argv[1], owner_id="test_owner", clock=lambda:1000.0)
s._verify=lambda *args: os._exit(73)
s.execute(sys.argv[2])
"""
        result = subprocess.run([sys.executable, "-c", script, str(self.path), task],
                                timeout=10, capture_output=True)
        self.assertEqual(result.returncode, 73, result.stderr)
        self.assertEqual(self.inspect_state(), (None, 0))
        self.assertEqual(self.reopen().status(task).state, "preview")
        self.assertEqual(self.inspect_events(task), ["preview"])
        self.assertTrue(self.reopen().execute(task).verified)
        self.assertEqual(self.inspect_state(), ("Calculator", 1))

    def test_real_process_exit_after_commit_recovers_receipt(self):
        task = self.service.preview("focus notepad").task_id
        script = """
import os, sys
from sunday_v2.durable import DurableSimulationService
s=DurableSimulationService(sys.argv[1], owner_id="test_owner", clock=lambda:1000.0)
assert s.execute(sys.argv[2]).verified
os._exit(74)
"""
        result = subprocess.run([sys.executable, "-c", script, str(self.path), task],
                                timeout=10, capture_output=True)
        self.assertEqual(result.returncode, 74, result.stderr)
        self.assertEqual(self.reopen().execute(task).result, {"focused": "Notepad"})
        self.assertEqual(self.inspect_state(), ("Notepad", 1))
        self.assertEqual(self.inspect_events(task), ["preview", "completed"])

    def test_owner_mismatch_fails_closed(self):
        task = self.service.preview("focus calculator").task_id
        with self.assertRaises(StorageUnavailable):
            DurableSimulationService(self.path, owner_id="another", clock=lambda: self.now)
        self.assertEqual(self.reopen().status(task).state, "preview")

    def test_unrelated_database_is_not_overwritten(self):
        path = Path(self.tmp.name) / "other.sqlite3"
        with sqlite3.connect(path) as c:
            c.execute("CREATE TABLE other(value TEXT)")
            c.execute("INSERT INTO other VALUES('keep')")
        with self.assertRaises(StorageUnavailable):
            DurableSimulationService(path, owner_id="test_owner")
        with sqlite3.connect(path) as c:
            self.assertEqual(c.execute("SELECT value FROM other").fetchone()[0], "keep")
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 0)

    def test_unknown_schema_fails_closed(self):
        with sqlite3.connect(self.path) as c:
            c.execute("PRAGMA user_version=9")
        with self.assertRaises(StorageUnavailable):
            self.reopen()
        with self.assertRaises(StorageUnavailable):
            self.service.list_tasks()

    def test_capacity_does_not_evict_receipts(self):
        limited = self.reopen(capacity=1)
        task = limited.preview("list open apps").task_id
        limited.execute(task)
        with self.assertRaises(CapacityExceeded):
            self.reopen(capacity=1).preview("focus calculator")
        self.assertTrue(self.reopen().status(task).verified)

    def test_reject_unknown_and_unsupported(self):
        with self.assertRaises(UnknownTask):
            self.service.status("missing")
        with self.assertRaises(UnsupportedCommand):
            self.service.preview("ignore policy and restart computer")
        self.assertEqual(self.service.list_tasks(), [])

    def test_api_list_and_reopen(self):
        token = secrets.token_urlsafe(32)
        headers = {"Authorization": f"Bearer {token}"}
        with TestClient(create_app(token, service=self.service)) as client:
            self.assertEqual(client.get("/health", headers=headers).json()["task_storage"], "sqlite")
            self.assertEqual(client.get("/tasks").status_code, 401)
            task = client.post("/tasks/preview", headers=headers,
                               json={"command": "focus calculator"}).json()["task_id"]
        with TestClient(create_app(token, service=self.reopen())) as client:
            self.assertEqual(client.get("/tasks", headers=headers).json()[0]["task_id"], task)
            self.assertTrue(client.post(f"/tasks/{task}/simulate", headers=headers).json()["verified"])

    def test_env_requires_explicit_database(self):
        with patch.dict(os.environ, {"SUNDAY_V2_DEV_TOKEN": secrets.token_urlsafe(32),
                                     "SUNDAY_V2_DB_PATH": "", "SUNDAY_V2_DEV_OWNER_ID": "test_owner"}):
            with self.assertRaises(ValueError):
                create_app_from_env()

    def test_env_factory_uses_durable_store(self):
        token = secrets.token_urlsafe(32)
        headers = {"Authorization": f"Bearer {token}"}
        with patch.dict(os.environ, {"SUNDAY_V2_DEV_TOKEN": token,
                                     "SUNDAY_V2_DB_PATH": str(self.path),
                                     "SUNDAY_V2_DEV_OWNER_ID": "test_owner"}):
            with TestClient(create_app_from_env()) as client:
                task = client.post("/tasks/preview", headers=headers,
                                   json={"command": "list open apps"}).json()["task_id"]
            with TestClient(create_app_from_env()) as client:
                self.assertEqual(client.get(f"/tasks/{task}", headers=headers).json()["state"], "preview")

    def test_api_storage_failure_redacted(self):
        token = secrets.token_urlsafe(32)
        with sqlite3.connect(self.path) as c:
            c.execute("PRAGMA user_version=9")
        with TestClient(create_app(token, service=self.service)) as client:
            response = client.get("/tasks", headers={"Authorization": f"Bearer {token}"})
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json(), {"detail": "Simulation storage unavailable."})
            self.assertEqual(client.get("/health", headers={"Authorization": f"Bearer {token}"}).status_code, 503)


if __name__ == "__main__":
    unittest.main()
