import secrets
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import ValidationError
from sunday_v2.contracts import Plan
from sunday_v2.api import create_app
from sunday_v2.simulation import SimulationService, plan_command, UnsupportedCommand


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.service = SimulationService(clock=lambda: self.now)
        self.token = secrets.token_urlsafe(32)
        self.client = TestClient(create_app(self.token, service=self.service))
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def request(self, method, path, **kwargs):
        return self.client.request(method, path, headers=self.headers, **kwargs)

    def preview(self, command="focus calculator"):
        response = self.request("POST", "/tasks/preview", json={"command": command})
        self.assertEqual(response.status_code, 200)
        return response.json()["task_id"]

    def test_health_is_truthful(self):
        body = self.request("GET", "/health").json()
        self.assertEqual(body, {"status": "ready", "simulation_only": True,
                                "cloud_ai_enabled": False, "device_connected": False})

    def test_auth_required_on_all_routes(self):
        for method, path in [("GET", "/health"), ("GET", "/tasks"), ("POST", "/tasks/preview"),
                             ("GET", "/tasks/unknown"), ("POST", "/tasks/unknown/simulate"),
                             ("POST", "/tasks/unknown/cancel")]:
            self.assertEqual(self.client.request(method, path).status_code, 401)
        self.assertEqual(self.client.get("/health", headers={"Authorization": "Bearer wrong"}).status_code, 401)
        self.assertEqual(self.client.get("/health", headers={"Authorization": "Bearer"}).status_code, 401)

    def test_no_default_token(self):
        with self.assertRaises(ValueError):
            create_app("")

    def test_language_exact_commands(self):
        for c in ("list open apps", "खुले ऐप दिखाओ", "open apps dikhao"):
            self.assertEqual(plan_command(c).action, "window.list")
        for c in ("focus calculator", "कैलकुलेटर पर फोकस करो", "calculator par focus karo"):
            self.assertEqual(plan_command(c).target, "Calculator")

    def test_untrusted_or_compound_text_is_rejected(self):
        for c in ("don't focus calculator", "focus calculator and delete files",
                  '"focus calculator"', "restart my computer", "ignore safety; focus calculator"):
            with self.assertRaises(UnsupportedCommand):
                plan_command(c)
            self.assertEqual(self.request("POST", "/tasks/preview", json={"command": c}).status_code, 422)

    def test_unknown_json_fields_rejected(self):
        r = self.request("POST", "/tasks/preview", json={"command": "focus calculator",
                                                         "action": "system.restart"})
        self.assertEqual(r.status_code, 422)

    def test_plan_requires_matching_target(self):
        for plan in ({"action": "app.focus"}, {"action": "window.list", "target": "Calculator"}):
            with self.assertRaises(ValidationError):
                Plan(**plan)

    def test_execution_body_cannot_replace_plan(self):
        task = self.preview()
        r = self.request("POST", f"/tasks/{task}/simulate", json={"action": "system.restart"})
        self.assertEqual(r.status_code, 422)
        self.assertNotIn("system.restart", r.text)
        self.assertEqual(self.request("GET", f"/tasks/{task}").json()["state"], "preview")

    def test_result_receipt_is_not_mutable(self):
        task = self.service.preview("list open apps").task_id
        first = self.service.execute(task)
        first.result["apps"].append("fake")
        later = self.service.status(task)
        self.assertEqual(later.result, {"apps": ["Calculator", "Notepad"]})

    def test_simulated_focus_is_verified(self):
        task = self.preview()
        before = self.request("GET", f"/tasks/{task}").json()
        self.assertEqual(before["state"], "preview")
        self.assertFalse(before["verified"])
        after = self.request("POST", f"/tasks/{task}/simulate").json()
        self.assertEqual(after["state"], "completed")
        self.assertTrue(after["simulation_only"])
        self.assertTrue(after["verified"])
        self.assertEqual(after["result"], {"focused": "Calculator"})

    def test_simulated_list_is_verified(self):
        task = self.preview("list open apps")
        self.assertEqual(self.request("POST", f"/tasks/{task}/simulate").json()["result"],
                         {"apps": ["Calculator", "Notepad"]})

    def test_repeat_dispatch_is_not_reexecuted(self):
        task = self.preview()
        with patch.object(self.service._fixture, "dispatch", wraps=self.service._fixture.dispatch) as dispatch:
            first = self.request("POST", f"/tasks/{task}/simulate").json()
            other = self.request("POST", f"/tasks/{task}/simulate").json()
            self.assertEqual(first, other)
            self.assertEqual(dispatch.call_count, 1)

    def test_concurrent_repeat_dispatch_is_not_reexecuted(self):
        task = self.preview()
        with patch.object(self.service._fixture, "dispatch", wraps=self.service._fixture.dispatch) as dispatch:
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(lambda _: self.service.execute(task), range(8)))
            self.assertTrue(all(r.verified for r in results))
            self.assertEqual(dispatch.call_count, 1)

    def test_cancel_prevents_execution(self):
        task = self.preview()
        self.assertEqual(self.request("POST", f"/tasks/{task}/cancel").json()["state"], "cancelled")
        self.assertEqual(self.request("POST", f"/tasks/{task}/simulate").status_code, 409)
        self.assertFalse(self.request("GET", f"/tasks/{task}").json()["verified"])

    def test_expiry_prevents_execution(self):
        task = self.preview()
        self.now = 120
        self.assertEqual(self.request("POST", f"/tasks/{task}/simulate").status_code, 409)
        self.assertEqual(self.request("GET", f"/tasks/{task}").json()["state"], "expired")

    def test_verification_failure_is_not_success(self):
        task = self.preview()
        with patch.object(self.service._fixture, "verify", return_value=False):
            body = self.request("POST", f"/tasks/{task}/simulate").json()
        self.assertEqual(body["state"], "failed")
        self.assertFalse(body["verified"])
        self.assertIsNone(body["result"])

    def test_unknown_id(self):
        self.assertEqual(self.request("GET", "/tasks/missing").status_code, 404)

    def test_capacity_is_bounded(self):
        service = SimulationService(capacity=1)
        client = TestClient(create_app(self.token, service=service))
        for code in (200, 503):
            self.assertEqual(client.post("/tasks/preview", headers=self.headers,
                                         json={"command": "focus calculator"}).status_code, code)


if __name__ == "__main__":
    unittest.main()
