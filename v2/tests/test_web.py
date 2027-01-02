"""Web shell is intentionally public but only the bearer-authenticated API has data."""
import re
import secrets
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from sunday_v2.api import create_app


class WebTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ("index.html", "manifest.webmanifest", "icon.svg", "sw.js"):
            (self.root / name).write_text("fixture", encoding="utf8")
        (self.root / "assets").mkdir()
        (self.root / "assets/index-abc123.js").write_text("console.log('fixture')", encoding="utf8")
        (self.root / "secret.txt").write_text("secret", encoding="utf8")
        self.token = secrets.token_urlsafe(32)
        self.client = TestClient(create_app(self.token, web_root=self.root))

    def test_shell_public_api_private(self):
        for path in ("/", "/manifest.webmanifest", "/icon.svg", "/sw.js", "/assets/index-abc123.js"):
            self.assertEqual(self.client.get(path).status_code, 200)
        for path in ("/health", "/tasks"):
            self.assertEqual(self.client.get(path).status_code, 401)

    def test_no_cache_or_external_content(self):
        for path in ("/", "/assets/index-abc123.js", "/health"):
            headers = self.client.get(path).headers
            self.assertEqual(headers["cache-control"], "no-store")
            self.assertEqual(headers["x-frame-options"], "DENY")
            self.assertEqual(headers["x-content-type-options"], "nosniff")
            self.assertEqual(headers["referrer-policy"], "no-referrer")
            self.assertIn("connect-src 'self'", headers["content-security-policy"])
            self.assertIn("frame-ancestors 'none'", headers["content-security-policy"])

    def test_static_does_not_expose_other_files(self):
        for path in ("/secret.txt", "/assets/secret.txt", "/assets/missing-abc.js",
                     "/assets/%2e%2e/secret.txt", "/assets/index-abc123.js.map", "/unknown"):
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_symlink_is_not_served(self):
        (self.root / "assets/leak-abc.js").symlink_to(self.root / "secret.txt")
        self.assertEqual(self.client.get("/assets/leak-abc.js").status_code, 404)

    def test_disabled_default_and_missing_build(self):
        self.assertEqual(TestClient(create_app(self.token)).get("/").status_code, 404)
        with self.assertRaises(ValueError):
            create_app(self.token, web_root=self.root / "missing")

    def test_built_bundle_routes_if_present(self):
        build = Path(__file__).resolve().parents[1] / "web/dist"
        if not build.is_dir():
            self.skipTest("Frontend build not present; run npm run build first.")
        client = TestClient(create_app(self.token, web_root=build))
        html = client.get("/")
        self.assertEqual(html.status_code, 200)
        assets = re.findall(r'"(/assets/[^"]+)"', html.text)
        self.assertEqual(len(assets), 2)
        for asset in assets:
            r = client.get(asset)
            self.assertEqual(r.status_code, 200)
            self.assertGreater(len(r.content), 100)
            self.assertEqual(r.headers["cache-control"], "no-store")
        self.assertEqual(client.get("/tasks").status_code, 401)

    def test_cross_origin_preflight_denied(self):
        r = self.client.options("/tasks/preview", headers={
            "Origin": "https://untrusted.example", "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        })
        self.assertNotIn("access-control-allow-origin", r.headers)
        self.assertNotIn("access-control-allow-credentials", r.headers)

if __name__ == "__main__":
    unittest.main()
