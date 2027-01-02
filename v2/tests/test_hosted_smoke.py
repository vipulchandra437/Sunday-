import asyncio
import json
import unittest
from dataclasses import replace
from unittest.mock import patch
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

from sunday_v2.api import create_app
from sunday_v2.cloud_lab import CloudDenied, GROQ_MODEL
from sunday_v2.hosted_smoke import Config, create_sandbox_app, create_sandbox_from_env

ORIGIN="https://sunday-sandbox.onrender.com"
OWNER=str(uuid4())
EMAIL="synthetic-owner@example.invalid"
GROQ="gsk_synthetic_not_a_real_key"
TOKEN="synthetic_access_token_000"
PUB="sb_publishable_synthetic_000"

class HostedSmokeTests(unittest.TestCase):
    def setUp(self):
        self.cfg=Config("a"*20,OWNER,EMAIL,PUB,GROQ,ORIGIN,True,True)
        self.calls=[]
        self.owner=OWNER
        self.admit=True
        self.groq_status=200
        self.model=GROQ_MODEL
        self.finish="stop"
        self.msg='{"answer":"Hello"}'
        self.auth_status=200
        self.client=TestClient(create_sandbox_app(self.cfg,transport=httpx.MockTransport(self.handle)))
        self.addCleanup(self.client.close)
        self.headers={"Origin":ORIGIN,"Authorization":"Bearer "+TOKEN}

    def handle(self, req):
        self.calls.append(req)
        if req.url.path=="/auth/v1/token":
            return httpx.Response(200,json={"access_token":TOKEN,"refresh_token":"secret-must-not-return"})
        if req.url.path=="/auth/v1/user":
            return httpx.Response(self.auth_status,json={"id":self.owner,"email":EMAIL})
        if req.url.path=="/rest/v1/rpc/reserve_sunday_smoke":
            return httpx.Response(200,json=self.admit)
        if req.url.host=="api.groq.com":
            return httpx.Response(self.groq_status,json={"model":self.model,"choices":[
                {"finish_reason":self.finish,"message":{"role":"assistant","content":self.msg}}]})
        raise AssertionError("Unexpected endpoint")

    def smoke(self, **kwargs):
        return self.client.post("/smoke",headers=self.headers,json={"language":"hinglish",
            "consent_external":True,**kwargs})

    def test_explicit_activation_and_fixed_origin(self):
        for changes in ({"origin":"https://evil.invalid"},{"free_plan_confirmed":False},
                        {"synthetic_approved":False},{"publishable_key":"sb_secret_synthetic"}):
            with self.assertRaises(CloudDenied):
                replace(self.cfg,**changes)
        with patch.dict("os.environ",{},clear=True),self.assertRaises(CloudDenied):
            create_sandbox_from_env()
        self.assertNotIn(GROQ,repr(self.cfg))
        self.assertNotIn(PUB,repr(self.cfg))
        self.assertNotIn(EMAIL,repr(self.cfg))

    def test_default_dev_has_no_sandbox_routes(self):
        dev=TestClient(create_app("a"*32))
        self.assertEqual(dev.post("/session").status_code,404)
        self.assertEqual(dev.post("/smoke").status_code,404)
        self.assertEqual(self.client.get("/tasks").status_code,404)

    def test_public_shell_has_no_credentials_and_security_headers(self):
        for path in ("/","/smoke.js","/smoke.css","/health"):
            r=self.client.get(path)
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.headers["cache-control"],"no-store")
            self.assertIn("connect-src 'self'",r.headers["content-security-policy"])
            self.assertNotIn(GROQ,r.text)
            self.assertNotIn(PUB,r.text)
            self.assertNotIn(EMAIL,r.text)
        self.assertEqual(self.calls,[])

    def test_login_private_and_no_refresh_token(self):
        r=self.client.post("/session",headers={"Origin":ORIGIN},
                           json={"email":EMAIL,"password":"synthetic-password"})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json(),{"access_token":TOKEN})
        self.assertEqual(len(self.calls),2)
        self.assertEqual(self.calls[0].url.params["grant_type"],"password")
        self.assertNotIn(GROQ,self.calls[0].content.decode())
        self.assertEqual(self.calls[1].headers["authorization"],"Bearer "+TOKEN)

    def test_wrong_email_no_request(self):
        r=self.client.post("/session",headers={"Origin":ORIGIN},
                           json={"email":"other@example.invalid","password":"synthetic-password"})
        self.assertEqual(r.status_code,403)
        self.assertFalse(self.calls)

    def test_origin_auth_and_strict_body_rejected(self):
        cases=[({"Authorization":"Bearer "+TOKEN},{"language":"en","consent_external":True},403),
               ({"Origin":ORIGIN},{"language":"en","consent_external":True},401),
               (self.headers,{"language":"en","consent_external":1},422),
               (self.headers,{"language":"en","consent_external":True,"message":"private"},422)]
        for headers,body,status in cases:
            self.assertEqual(self.client.post("/smoke",headers=headers,json=body).status_code,status)
        self.assertEqual(self.calls,[])
        r=self.client.post("/smoke",headers=self.headers,json={"language":"x"*5000})
        self.assertEqual(r.status_code,413)

    def raw_smoke(self, content, headers=None):
        async def request():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=self.client.app), base_url=ORIGIN
            ) as client:
                return await client.post("/smoke", headers=[
                    *self.headers.items(), ("content-type", "application/json"),
                    *(headers or []),
                ], content=content)
        return asyncio.run(request())

    def test_actual_body_limit_and_declared_size_mismatch(self):
        body = b'{"language":"en","consent_external":true}'
        for content, declared in (
            (body + b" " * 5000, "40"),
            (body, str(len(body) + 1)),
            (body, "0"),
        ):
            with self.subTest(declared=declared):
                r = self.raw_smoke(content, [("content-length", declared)])
                self.assertEqual(r.status_code, 413)
                self.assertEqual(r.headers["cache-control"], "no-store")
        self.assertEqual(self.calls, [])

    def test_ambiguous_headers_and_json_refused(self):
        body = b'{"language":"en","consent_external":true}'
        for headers in (
            [("origin", ORIGIN)],
            [("authorization", "Bearer " + TOKEN)],
            [("content-length", str(len(body))), ("content-length", str(len(body)))],
            [("content-encoding", "gzip")],
        ):
            with self.subTest(headers=[name for name, _ in headers]):
                self.assertIn(self.raw_smoke(body, headers).status_code, (403, 413))
        for content in (
            b'{"language":"en","language":"hi","consent_external":true}',
            b'{"language":"en","consent_external":false,"consent_external":true}',
        ):
            self.assertEqual(self.raw_smoke(content).status_code, 422)
        self.assertEqual(self.calls, [])

    def test_chunked_asgi_delivery_timeout_and_disconnect(self):
        body = b'{"language":"en","consent_external":true}'

        async def run(messages):
            sent = []
            iterator = iter(messages)
            async def receive():
                try:
                    return next(iterator)
                except StopIteration:
                    await asyncio.sleep(1)
                    return {"type": "http.disconnect"}
            async def send(message):
                sent.append(message)
            scope = {
                "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
                "method": "POST", "scheme": "https", "path": "/smoke",
                "query_string": b"", "root_path": "",
                "headers": [
                    (b"origin", ORIGIN.encode()),
                    (b"authorization", ("Bearer " + TOKEN).encode()),
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                ],
            }
            with patch("sunday_v2.smoke_guard.BODY_TIMEOUT", 0.01):
                await self.client.app(scope, receive, send)
            return [message["status"] for message in sent
                    if message["type"] == "http.response.start"]

        first = {"type": "http.request", "body": body[:10], "more_body": True}
        self.assertEqual(asyncio.run(run([first])), [408])
        self.assertEqual(asyncio.run(run([first, {"type": "http.disconnect"}])), [])
        self.assertEqual(self.calls, [])
        last = {"type": "http.request", "body": body[10:], "more_body": False}
        self.assertEqual(asyncio.run(run([first, last])), [200])
        self.assertEqual(len(self.calls), 3)

    def test_wrong_user_and_expired_auth_no_reservation(self):
        self.owner=str(uuid4())
        self.assertEqual(self.smoke().status_code,403)
        self.owner=OWNER
        self.auth_status=401
        self.assertEqual(self.smoke().status_code,403)
        self.assertEqual([x.url.path for x in self.calls],["/auth/v1/user"]*2)

    def test_reservation_denial_no_provider_call(self):
        for value in (False,{"ok":True},1,None):
            self.admit=value
            self.assertEqual(self.smoke().status_code,403)
        self.assertTrue(all(x.url.host.endswith(".supabase.co") for x in self.calls))

    def test_success_fixed_synthetic_payload_and_credential_isolation(self):
        r=self.smoke()
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json(),{"answer":"Hello","model":GROQ_MODEL,"synthetic_only":True})
        self.assertEqual([x.url.path for x in self.calls],
                         ["/auth/v1/user","/rest/v1/rpc/reserve_sunday_smoke","/openai/v1/chat/completions"])
        groq=self.calls[-1]
        body=json.loads(groq.content)
        self.assertEqual(body["messages"][-1]["content"],"Say hello in Hinglish in one short sentence.")
        self.assertEqual(body["max_completion_tokens"],128)
        self.assertNotIn("tools",body)
        self.assertNotIn(TOKEN,groq.content.decode())
        self.assertNotIn(EMAIL,groq.content.decode())
        self.assertEqual(groq.headers["authorization"],"Bearer "+GROQ)
        self.assertNotIn("apikey",groq.headers)
        self.assertTrue(all(GROQ not in str(x.headers) for x in self.calls[:2]))

    def test_provider_error_and_invalid_response_no_retry(self):
        self.groq_status=429
        self.assertEqual(self.smoke().status_code,403)
        self.groq_status=200
        self.finish="length"
        self.assertEqual(self.smoke().status_code,403)
        self.finish="stop"
        self.msg='{"answer":"ok","tool":"restart"}'
        self.assertEqual(self.smoke().status_code,403)
        self.assertEqual(sum(r.url.host=="api.groq.com" for r in self.calls),3)

if __name__=="__main__":
    unittest.main()
