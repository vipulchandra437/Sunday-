"""Separate, fixed synthetic cloud smoke service. Not the developer simulation API."""
from __future__ import annotations

import os
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path
from time import monotonic
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import Field, ValidationError, field_validator

from sunday_v2.cloud_lab import CloudDenied, GROQ_MODEL, GROQ_URL, ChatAnswer, _decode, _request, _secret, _uuid
from sunday_v2.contracts import Strict

_PROMPTS = {
    "en": "Say hello in English in one short sentence.",
    "hi": "Say hello in Hindi in one short sentence.",
    "hinglish": "Say hello in Hinglish in one short sentence.",
}


@dataclass(frozen=True)
class Config:
    project_ref: str
    owner_id: str
    owner_email: str = field(repr=False)
    publishable_key: str = field(repr=False)
    groq_key: str = field(repr=False)
    origin: str
    # Two distinct operator attestations. Neither proves the live account is free.
    free_plan_confirmed: bool
    synthetic_approved: bool

    def __post_init__(self):
        if not re.fullmatch(r"[a-z0-9]{20}", self.project_ref):
            raise CloudDenied("Invalid sandbox configuration.")
        _uuid(self.owner_id)
        if (not self.publishable_key.startswith("sb_publishable_")
                or not self.groq_key.startswith("gsk_")
                or not re.fullmatch(r"https://[a-z0-9-]+\.onrender\.com", self.origin)
                or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", self.owner_email)
                or self.free_plan_confirmed is not True or self.synthetic_approved is not True):
            raise CloudDenied("Sandbox activation requirements not met.")
        _secret(self.publishable_key)
        _secret(self.groq_key)


class Login(Strict):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=256, repr=False)


class Smoke(Strict):
    language: Literal["en", "hi", "hinglish"]
    consent_external: Literal[True]

    @field_validator("consent_external", mode="before")
    @classmethod
    def explicit_consent(cls, value):
        if value is not True:
            raise ValueError("Explicit consent required.")
        return value


class Sandbox:
    def __init__(self, config: Config, *, transport: httpx.MockTransport | None = None):
        self.config = config
        self.base = f"https://{config.project_ref}.supabase.co"
        # Test injection must be exactly MockTransport; production has fixed HTTPS endpoints,
        # no redirects, no env proxy, no alternate provider. No network request on startup.
        if transport is not None and type(transport) is not httpx.MockTransport:
            raise CloudDenied("Invalid test transport.")
        self.client = httpx.Client(transport=transport, timeout=httpx.Timeout(10, connect=5),
                                   follow_redirects=False, trust_env=False)
        self.lock = threading.Lock()
        self.login_lock = threading.Lock()
        self.last_login = -100.0

    def close(self):
        self.client.close()

    def headers(self, token=None):
        headers = {"apikey": self.config.publishable_key}
        if token is not None:
            headers["Authorization"] = "Bearer " + _secret(token)
        return headers

    def verify(self, token):
        raw = _request(self.client, "GET", self.base + "/auth/v1/user",
                       headers=self.headers(token))
        if (not isinstance(raw, dict) or _uuid(raw.get("id")) != self.config.owner_id
                or not isinstance(raw.get("email"), str)
                or raw["email"].casefold() != self.config.owner_email.casefold()):
            raise CloudDenied("Account not authorized.")

    def login(self, login: Login):
        if login.email.casefold() != self.config.owner_email.casefold():
            raise CloudDenied("Account not authorized.")
        with self.login_lock:
            now = monotonic()
            if now - self.last_login < 3:
                raise CloudDenied("Login unavailable.")
            self.last_login = now
        raw = _request(self.client, "POST", self.base + "/auth/v1/token",
                       headers=self.headers(), params={"grant_type": "password"},
                       json={"email": login.email, "password": login.password})
        if not isinstance(raw, dict):
            raise CloudDenied("Login unavailable.")
        token = _secret(raw.get("access_token"))
        self.verify(token)
        # No refresh token returned, persisted, or automatically refreshed.
        return {"access_token": token}

    def smoke(self, token: str, body: Smoke):
        if not self.lock.acquire(blocking=False):
            raise CloudDenied("A smoke request is already in progress.")
        try:
            self.verify(token)
            headers = self.headers(token)
            reserved = _request(self.client, "POST", self.base + "/rest/v1/rpc/reserve_sunday_smoke",
                                headers=headers, json={})
            if reserved is not True:
                raise CloudDenied("Sandbox admission unavailable or exhausted.")
            raw = _request(self.client, "POST", GROQ_URL,
                headers={"Authorization": "Bearer " + self.config.groq_key},
                json={"model": GROQ_MODEL, "messages": [
                    {"role": "system", "content": "Return only a JSON object with a short greeting. No tools."},
                    {"role": "user", "content": _PROMPTS[body.language]},
                ], "max_completion_tokens": 128, "temperature": 0, "stream": False,
                    "response_format": {"type": "json_schema", "json_schema": {
                        "name": "greeting", "strict": True, "schema": {
                            "type": "object", "properties": {"answer": {"type": "string"}},
                            "required": ["answer"], "additionalProperties": False}}}})
            try:
                if raw["model"] != GROQ_MODEL or len(raw["choices"]) != 1:
                    raise ValueError
                choice = raw["choices"][0]
                msg = choice["message"]
                if (choice["finish_reason"] != "stop" or msg.get("role") != "assistant"
                        or msg.get("tool_calls") or msg.get("function_call") or msg.get("refusal")):
                    raise ValueError
                answer = ChatAnswer.model_validate(_decode(msg["content"]))
                if not answer.answer.strip():
                    raise ValueError
            except (KeyError, IndexError, TypeError, AttributeError, ValueError, ValidationError):
                raise CloudDenied("Unverified provider response.") from None
            return {"answer": answer.answer, "model": GROQ_MODEL, "synthetic_only": True}
        finally:
            self.lock.release()


def create_sandbox_app(config: Config, *, transport: httpx.MockTransport | None = None) -> FastAPI:
    sandbox = Sandbox(config, transport=transport)
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def lifespan(_app):
        try:
            yield
        finally:
            sandbox.close()

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    shell = Path(__file__).parent / "smoke_web"

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.method == "POST":
            length = request.headers.get("content-length", "")
            if request.headers.get("origin") != config.origin:
                response = JSONResponse({"detail": "Invalid request origin."}, status_code=403)
            elif (not length.isascii() or not length.isdecimal() or len(length) > 4
                  or int(length) > 4096 or request.headers.get("transfer-encoding")
                  or request.headers.get("content-type", "").split(";")[0] != "application/json"):
                response = JSONResponse({"detail": "Invalid request body."}, status_code=413)
            else:
                response = await call_next(request)
        else:
            response = await call_next(request)
        response.headers.update({
            "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY",
            "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; "
            "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
        })
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(_request, _exc):
        return JSONResponse({"detail": "Invalid request."}, status_code=422)

    @app.exception_handler(CloudDenied)
    async def denied(_request, _exc):
        return JSONResponse({"detail": "Sandbox request refused or unavailable."}, status_code=403)

    @app.get("/")
    def index():
        return FileResponse(shell / "index.html")

    @app.get("/smoke.js")
    def script():
        return FileResponse(shell / "smoke.js", media_type="application/javascript")

    @app.get("/smoke.css")
    def styles():
        return FileResponse(shell / "smoke.css", media_type="text/css")

    @app.get("/health")
    def health():
        return {"mode": "synthetic-smoke-only", "device_connected": False,
                "live_account_verified": False}  # public liveness, not readiness or free-plan proof

    @app.post("/session")
    def login(body: Login):
        return sandbox.login(body)

    @app.post("/smoke")
    def smoke(body: Smoke, authorization: str | None = Header(default=None)):
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(401, "Authentication required.")
        return sandbox.smoke(authorization[7:], body)

    return app


def create_sandbox_from_env() -> FastAPI:
    """Only explicit isolated synthetic sandbox launch after owner approval, NOT dev app."""
    project_url = os.environ.get("SUPABASE_URL", "")
    match = re.fullmatch(r"https://([a-z0-9]{20})\.supabase\.co/?", project_url)
    if not match:
        raise CloudDenied("Invalid sandbox configuration.")
    config = Config(project_ref=match.group(1), owner_id=os.environ.get("SUNDAY_OWNER_ID", ""),
        owner_email=os.environ.get("SUNDAY_OWNER_EMAIL", ""),
        publishable_key=os.environ.get("SUPABASE_PUBLISHABLE_KEY", ""),
        groq_key=os.environ.get("GROQ_API_KEY", ""), origin=os.environ.get("SUNDAY_ORIGIN", ""),
        free_plan_confirmed=os.environ.get("SUNDAY_FREE_PLAN_CONFIRMED")=="yes",
        synthetic_approved=os.environ.get("SUNDAY_SYNTHETIC_SMOKE_APPROVED")=="yes")
    return create_sandbox_app(config)
