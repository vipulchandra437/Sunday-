import json
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import httpx
from pydantic import ValidationError

from sunday_v2.cloud_lab import (
    ChatRequest, CloudDenied, GROQ_MODEL, GROQ_URL, GroqLab, Preference,
    SupabaseLab, validate_proposal,
)
from sunday_v2.cloud_quota import QuotaDenied, QuotaLedger

KEY = "synthetic-key-not-real-000"
USER_TOKEN = "synthetic-owner-token-000"
REF = "a" * 20


def reply(content='{"answer":"Namaste"}', *, finish="stop", model=GROQ_MODEL, **message):
    return httpx.Response(200, json={"model": model, "choices": [{
        "finish_reason": finish, "message": {"role": "assistant", "content": content, **message}
    }]})


class QuotaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "quota.sqlite"
        self.now = 100.0

    def ledger(self, **kwargs):
        return QuotaLedger(self.path, owner="owner", clock=lambda: self.now, **kwargs)

    def test_minute_day_and_units_limits(self):
        q = self.ledger(day_requests=3, minute_requests=2, day_units=10)
        q.reserve(3)
        q.reserve(3)
        with self.assertRaises(QuotaDenied):
            q.reserve(1)
        self.now = 120
        with self.assertRaises(QuotaDenied):
            q.reserve(5)
        q.reserve(4)
        with self.assertRaises(QuotaDenied):
            q.reserve(1)
        self.now = 86400
        q.reserve(10)

    def test_restart_and_owner_binding(self):
        self.ledger(minute_requests=1).reserve(1)
        with self.assertRaises(QuotaDenied):
            self.ledger(minute_requests=1).reserve(1)
        with self.assertRaises(QuotaDenied):
            QuotaLedger(self.path, owner="another")

    def test_reopening_with_different_limits_rejected(self):
        self.ledger(minute_requests=1).reserve(1)
        with self.assertRaises(QuotaDenied):
            self.ledger(minute_requests=20)

    def test_rollback_after_denial(self):
        q = self.ledger(minute_requests=1)
        q.reserve(1)
        self.now = 110
        with self.assertRaises(QuotaDenied):
            q.reserve(1)
        self.now = 105
        with self.assertRaises(QuotaDenied):
            q.reserve(1)
        self.now = 120
        q.reserve(1)

    def test_concurrent_admission(self):
        q = self.ledger(minute_requests=3, day_requests=5)
        other = self.ledger(minute_requests=3, day_requests=5)

        def attempt(i):
            try:
                (q if i % 2 else other).reserve(1)
                return True
            except QuotaDenied:
                return False

        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(attempt, range(32))), 3)

    def test_unrelated_db_preserved(self):
        with sqlite3.connect(self.path) as c:
            c.execute("CREATE TABLE original (data TEXT)")
            c.execute("INSERT INTO original VALUES ('keep')")
        with self.assertRaises(QuotaDenied):
            self.ledger()
        with sqlite3.connect(self.path) as c:
            self.assertEqual(c.execute("SELECT * FROM original").fetchall(), [("keep",)])

    def test_invalid_units_and_clock(self):
        q = self.ledger()
        for units in (0, -1, True, 1.5):
            with self.assertRaises(QuotaDenied):
                q.reserve(units)
        for now in (float("nan"), float("inf"), -1):
            self.now = now
            with self.assertRaises(QuotaDenied):
                q.reserve(1)


class GroqTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "quota.sqlite"
        self.calls = []
        self.request = ChatRequest(message="Namaste, explain clouds", consent_external=True,
                                   synthetic_only=True)

    def lab(self, handler, **limits):
        def spy(request):
            self.calls.append(request)
            return handler(request)
        ledger = QuotaLedger(self.path, owner="owner", **limits)
        lab = GroqLab(credential=KEY, ledger=ledger, transport=httpx.MockTransport(spy))
        self.addCleanup(lab.close)
        return lab

    def test_protocol_and_no_external_live_transport(self):
        lab = self.lab(lambda _: reply())
        self.assertEqual(lab.chat(self.request).answer, "Namaste")
        req = self.calls[0]
        self.assertEqual(str(req.url), GROQ_URL)
        self.assertEqual(req.headers["authorization"], "Bearer " + KEY)
        body = json.loads(req.content)
        self.assertEqual(body["model"], GROQ_MODEL)
        self.assertTrue(body["response_format"]["json_schema"]["strict"])
        self.assertFalse(body["stream"])
        self.assertEqual(body["max_completion_tokens"], 256)
        self.assertNotIn("tools", body)
        self.assertNotIn(KEY, req.content.decode())
        with self.assertRaises(CloudDenied):
            GroqLab(credential=KEY, ledger=QuotaLedger(self.path, owner="owner"),
                    transport=httpx.HTTPTransport())

    def test_consent_required_strict(self):
        for value in (False, 1, "true", None):
            with self.assertRaises(ValidationError):
                ChatRequest(message="hi", consent_external=value, synthetic_only=True)
        lab = self.lab(lambda _: reply())
        bad = ChatRequest.model_construct(message="hi", consent_external=False, synthetic_only=True)
        with self.assertRaises(CloudDenied):
            lab.chat(bad)
        self.assertEqual(self.calls, [])

    def test_failed_call_charged_no_retry(self):
        lab = self.lab(lambda _: httpx.Response(429, text="private"), minute_requests=1)
        for _ in range(2):
            with self.assertRaisesRegex(CloudDenied, "refused|admission") as failure:
                lab.chat(self.request)
            self.assertNotIn("private", str(failure.exception))
        self.assertEqual(len(self.calls), 1)

    def test_invalid_provider_payloads(self):
        cases = [
            reply(model="wrong"), reply(finish="length"),
            reply(tool_calls=[{"id": "unexpected"}]),
            reply('{"answer":"ok","action":"restart"}'),
            reply('{"answer":"ok","answer":"duplicate"}'),
            reply('not-json'), reply('{"answer":""}'), reply('{"answer":"  "}'),
            httpx.Response(200, content=b"x" * 65537),
            httpx.Response(302, headers={"location": "https://example.invalid"}),
        ]
        lab = self.lab(lambda _: cases.pop(0), minute_requests=20)
        for _ in range(10):
            with self.assertRaises(CloudDenied):
                lab.chat(self.request)
        self.assertEqual(len(self.calls), 10)

    def test_timeout_redacted_and_no_retry(self):
        def timeout(req):
            raise httpx.ReadTimeout(KEY, request=req)
        lab = self.lab(timeout)
        with self.assertRaises(CloudDenied) as exc:
            lab.chat(self.request)
        self.assertNotIn(KEY, str(exc.exception))
        self.assertEqual(len(self.calls), 1)

    def test_single_flight(self):
        started, end = threading.Event(), threading.Event()

        def delayed(_):
            started.set()
            end.wait(3)
            return reply()

        lab = self.lab(delayed)
        with ThreadPoolExecutor(max_workers=2) as pool:
            pending = pool.submit(lab.chat, self.request)
            try:
                self.assertTrue(started.wait(2))
                with self.assertRaisesRegex(CloudDenied, "progress"):
                    lab.chat(self.request)
            finally:
                end.set()
            self.assertEqual(pending.result().answer, "Namaste")
        self.assertEqual(len(self.calls), 1)


class ProposalTests(unittest.TestCase):
    def test_exact_grounding(self):
        good = {"action": "app.focus", "target": "Calculator"}
        self.assertEqual(validate_proposal("कैलकुलेटर पर फोकस करो", good).target, "Calculator")
        for command in ("restart my PC", "focus calculator and delete files", "focus notepad",
                        "how to focus calculator", '"focus calculator"'):
            with self.assertRaises(CloudDenied):
                validate_proposal(command, good)

    def test_extra_or_forbidden_fields(self):
        for proposal in ({"action": "app.focus", "target": "Calculator", "approved": True},
                         {"action": "system.restart", "target": None},
                         {"action": "app.focus", "target": "Explorer"}):
            with self.assertRaises(CloudDenied):
                validate_proposal("focus calculator", proposal)


class SupabaseTests(unittest.TestCase):
    def setUp(self):
        self.owner = str(uuid4())
        self.calls = []
        self.rows = {}

    def lab(self, override=None):
        def handler(req):
            self.calls.append(req)
            if override:
                special = override(req)
                if special is not None:
                    return special
            if req.url.path == "/auth/v1/user":
                return httpx.Response(200, json={"id": self.owner})
            if req.method == "POST":
                row = json.loads(req.content)
                self.rows[row["key"]] = row
                return httpx.Response(201, json=[row])
            if req.method == "DELETE":
                key = req.url.params["key"].removeprefix("eq.")
                row = self.rows.pop(key, None)
                return httpx.Response(200, json=[] if row is None else [row])
            return httpx.Response(200, json=list(self.rows.values()))
        lab = SupabaseLab(project_ref=REF, publishable_key="sb_publishable_synthetic",
                          owner_id=self.owner, transport=httpx.MockTransport(handler))
        self.addCleanup(lab.close)
        return lab

    def test_scoped_write_read_delete(self):
        lab = self.lab()
        pref = Preference(key="language", value="hinglish")
        self.assertEqual(lab.put_preference(USER_TOKEN, pref, consent_store=True), pref)
        self.assertEqual(lab.list_preferences(USER_TOKEN), [pref])
        lab.delete_preference(USER_TOKEN, "language")
        self.assertEqual(lab.list_preferences(USER_TOKEN), [])
        for req in self.calls:
            self.assertEqual(req.url.host, REF + ".supabase.co")
            self.assertEqual(req.headers["authorization"], "Bearer " + USER_TOKEN)
            self.assertEqual(req.headers["apikey"], "sb_publishable_synthetic")
            if req.method in ("GET", "DELETE") and req.url.path.startswith("/rest"):
                self.assertEqual(req.url.params["owner_id"], "eq." + self.owner)

    def test_wrong_owner_or_unauthenticated_never_reads(self):
        for response in (httpx.Response(200,json={"id":str(uuid4())}), httpx.Response(401),
                         httpx.Response(200,json={"id":""})):
            lab = self.lab(lambda _: response)
            with self.assertRaises(CloudDenied):
                lab.list_preferences(USER_TOKEN)
        self.assertTrue(all(req.url.path == "/auth/v1/user" for req in self.calls))

    def test_consent_and_preference_validation(self):
        lab = self.lab()
        with self.assertRaises(CloudDenied):
            lab.put_preference(USER_TOKEN, Preference(key="theme",value="dark"), consent_store=False)
        with self.assertRaises(CloudDenied):
            lab.put_preference(USER_TOKEN, Preference(key="theme",value="hi"), consent_store=True)
        with self.assertRaises(ValidationError):
            Preference(key="theme", value="arbitrary content")
        self.assertEqual(self.calls, [])

    def test_cross_owner_return_rejected(self):
        lab = self.lab(lambda req: httpx.Response(200,json=[
            {"owner_id":str(uuid4()),"key":"theme","value":"dark"}
        ]) if req.url.path.startswith("/rest") else None)
        with self.assertRaises(CloudDenied):
            lab.list_preferences(USER_TOKEN)

    def test_write_receipt_must_match(self):
        lab = self.lab(lambda req: httpx.Response(201,json=[
            {"owner_id":self.owner,"key":"theme","value":"light"}
        ]) if req.method == "POST" else None)
        with self.assertRaises(CloudDenied):
            lab.put_preference(USER_TOKEN,Preference(key="theme",value="dark"),consent_store=True)

    def test_delete_verified_by_read(self):
        self.rows["theme"]={"owner_id":self.owner,"key":"theme","value":"dark"}
        lab = self.lab(lambda req: httpx.Response(200,json=[]) if req.method=="DELETE" else None)
        with self.assertRaises(CloudDenied):
            lab.delete_preference(USER_TOKEN,"theme")

    def test_service_key_and_arbitrary_host_rejected(self):
        for ref,key in ((REF,"sb_secret_synthetic"),("example.com","sb_publishable_synthetic")):
            with self.assertRaises(CloudDenied):
                SupabaseLab(project_ref=ref,publishable_key=key,owner_id=self.owner,
                            transport=httpx.MockTransport(lambda _:httpx.Response(200)))


if __name__ == "__main__":
    unittest.main()
