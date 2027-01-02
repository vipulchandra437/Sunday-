"""Bounded ASGI ingress for the isolated synthetic smoke app only."""
from __future__ import annotations

import asyncio
import re

from starlette.datastructures import MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from sunday_v2.cloud_lab import CloudDenied, _decode

MAX_BODY = 4096
BODY_TIMEOUT = 5
SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; "
        "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    ),
}


class SmokeIngress:
    def __init__(self, app: ASGIApp, *, origin: str):
        self.app = app
        self.origin = origin.encode("ascii")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def secure_send(message):
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message).update(SECURITY_HEADERS)
            await send(message)

        async def reject(status: int, detail: str):
            await JSONResponse({"detail": detail}, status_code=status)(
                scope, receive, secure_send
            )

        if scope["method"] != "POST":
            await self.app(scope, receive, secure_send)
            return

        # Reject ambiguity before normalization by the framework.
        headers: dict[bytes, list[bytes]] = {}
        for name, value in scope["headers"]:
            headers.setdefault(name.lower(), []).append(value)
        if headers.get(b"origin") != [self.origin] or len(
            headers.get(b"authorization", [])
        ) > 1:
            await reject(403, "Invalid request origin or authorization.")
            return
        lengths = headers.get(b"content-length", [])
        types = headers.get(b"content-type", [])
        if (
            len(lengths) != 1
            or not re.fullmatch(rb"[0-9]{1,4}", lengths[0])
            or int(lengths[0]) > MAX_BODY
            or len(types) != 1
            or types[0].split(b";", 1)[0].strip().lower() != b"application/json"
            or b"transfer-encoding" in headers
            or b"content-encoding" in headers
        ):
            await reject(413, "Invalid request body.")
            return

        expected = int(lengths[0])
        body = bytearray()
        overflow = False
        try:
            async with asyncio.timeout(BODY_TIMEOUT):
                while True:
                    message = await receive()
                    if message["type"] == "http.disconnect":
                        return
                    chunk = message.get("body", b"")
                    if len(body) + len(chunk) > min(MAX_BODY, expected):
                        overflow = True
                        break
                    body.extend(chunk)
                    if not message.get("more_body", False):
                        break
        except TimeoutError:
            await reject(408, "Request body timed out.")
            return
        if overflow or len(body) != expected:
            await reject(413, "Invalid request body.")
            return
        try:
            if not isinstance(_decode(bytes(body).decode("utf-8")), dict):
                raise CloudDenied("Invalid request.")
        except (CloudDenied, UnicodeError):
            await reject(422, "Invalid request.")
            return

        # Replay only the validated bounded body; downstream schema validation still applies.
        delivered = False

        async def validated_receive():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, validated_receive, secure_send)
