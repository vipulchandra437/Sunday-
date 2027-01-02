"""Local verification of the actual Vercel entrypoint, not a hosted build."""
import importlib.util
import os
from pathlib import Path
import tomllib
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def load_entrypoint():
    spec = importlib.util.spec_from_file_location("vercel_probe_test", ROOT / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


class VercelProbeTests(unittest.TestCase):
    def test_explicit_entrypoint_and_python_version(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())
        self.assertEqual(project["tool"]["vercel"]["entrypoint"], "app:app")
        self.assertEqual(project["project"]["requires-python"], ">=3.12,<3.13")

    def test_no_secrets_required_and_clear_health(self):
        with patch.dict(os.environ, {}, clear=True):
            with TestClient(load_entrypoint()) as client:
                response = client.get("/health")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {
                    "mode": "deployment-check-only", "backend": "responding",
                    "cloud_ai_enabled": False, "database_connected": False,
                    "device_connected": False, "live_account_verified": False,
                })

    def test_status_page_accurate_and_headers(self):
        with TestClient(load_entrypoint()) as client:
            response = client.get("/")
            self.assertEqual(response.status_code, 200)
            self.assertIn("This is not the AI assistant yet", response.text)
            self.assertIn("Not activated", response.text)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertIn("default-src 'none'", response.headers["content-security-policy"])
            self.assertEqual(response.headers["x-frame-options"], "DENY")

    def test_existing_flags_cannot_activate_or_expose_legacy_routes(self):
        # Even mistakenly copied activation flags or credentials cannot enable this probe.
        markers = {
            "SUNDAY_FREE_PLAN_CONFIRMED": "yes", "SUNDAY_SYNTHETIC_SMOKE_APPROVED": "yes",
            "GROQ_API_KEY": "internal-test-marker", "SUNDAY_V2_DEV_TOKEN": "internal-dev-marker",
        }
        with patch.dict(os.environ, markers, clear=True):
            with TestClient(load_entrypoint()) as client:
                for path in ("/session", "/smoke", "/tasks", "/tasks/preview",
                             "/docs", "/openapi.json"):
                    for method in ("get", "post"):
                        response = getattr(client, method)(path)
                        self.assertEqual(response.status_code, 404)
                        self.assertNotIn("internal-test-marker", response.text)
                        self.assertNotIn("internal-dev-marker", response.text)
                for path in ("/", "/health"):
                    response = client.get(path)
                    for value in ("internal-test-marker", "internal-dev-marker"):
                        self.assertNotIn(value, response.text)
                self.assertIs(client.get("/health").json()["cloud_ai_enabled"], False)
