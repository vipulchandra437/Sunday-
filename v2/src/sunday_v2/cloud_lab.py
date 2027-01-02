"""Protocol-ready cloud integration lab. Only explicit MockTransport is accepted.

No runtime factory, user endpoint, provider key lookup, real outbound call or device action.
HTTP contracts are exercised against synthetic responses, never reported as live service evidence.
"""
from __future__ import annotations

import json
import re
import threading
from uuid import UUID
from typing import Literal

import httpx
from pydantic import Field, ValidationError, field_validator

from sunday_v2.cloud_quota import QuotaLedger, QuotaDenied
from sunday_v2.contracts import Plan, Strict
from sunday_v2.simulation import plan_command, UnsupportedCommand

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-20b"
MAX_RESPONSE_BYTES = 64 * 1024
MAX_COMPLETION = 256
_SYSTEM = ("Answer the user's text in their language; you are a chat-only assistant. "
           "No tools, device access or execution claims. Return the requested JSON object.")


class CloudDenied(RuntimeError):
    """Redacted external integration error, with no body or credential."""


class ChatRequest(Strict):
    message: str = Field(min_length=1, max_length=1000)
    consent_external: Literal[True]
    synthetic_only: Literal[True]

    @field_validator("consent_external", "synthetic_only", mode="before")
    @classmethod
    def explicit_true(cls, value):
        if value is not True:
            raise ValueError("Explicit consent required.")
        return value


class ChatAnswer(Strict):
    answer: str = Field(min_length=1, max_length=4000)


class Preference(Strict):
    key: Literal["language", "theme"]
    value: Literal["en", "hi", "hinglish", "light", "dark", "system"]

    def checked(self):
        if ((self.key == "language" and self.value not in ("en", "hi", "hinglish"))
                or (self.key == "theme" and self.value not in ("light", "dark", "system"))):
            raise CloudDenied("Invalid preference.")
        return self


def _secret(value: str, minimum: int = 16, maximum: int = 4096) -> str:
    if (not isinstance(value, str) or not minimum <= len(value) <= maximum
            or not value.isascii() or any(c.isspace() or ord(c) < 33 or ord(c) > 126 for c in value)):
        raise CloudDenied("Invalid credential configuration.")
    return value


def _uuid(value: object) -> str:
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError
        return value
    except (ValueError, TypeError):
        raise CloudDenied("Invalid identity.") from None


def _client(transport: httpx.MockTransport) -> httpx.Client:
    if type(transport) is not httpx.MockTransport:
        raise CloudDenied("Live network transport is not enabled.")
    return httpx.Client(transport=transport, timeout=10.0, trust_env=False,
                        follow_redirects=False)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field.")
        result[key] = value
    return result


def _decode(raw: bytes | str):
    try:
        return json.loads(raw, object_pairs_hook=_unique_pairs,
                          parse_constant=lambda _v: (_ for _ in ()).throw(ValueError()))
    except (ValueError, UnicodeError, RecursionError, TypeError):
        raise CloudDenied("Invalid service response.") from None


def _request(client, method, url, *, headers, expected=(200,), **kwargs):
    try:
        with client.stream(method, url, headers=headers, **kwargs) as response:
            if response.status_code not in expected:
                # No redirects, automatic retries, alternate providers or error bodies.
                raise CloudDenied("Service request refused or unavailable.")
            chunks = bytearray()
            for chunk in response.iter_bytes(chunk_size=4096):
                if len(chunks) + len(chunk) > MAX_RESPONSE_BYTES:
                    raise CloudDenied("Service response too large.")
                chunks.extend(chunk)
            if not chunks:
                return None
            return _decode(bytes(chunks))
    except (httpx.HTTPError, ValueError, RuntimeError) as exc:
        if isinstance(exc, CloudDenied):
            raise
        raise CloudDenied("Service request unavailable.") from None


def validate_proposal(command: str, proposal: object) -> Plan:
    """Strict schema plus independently derived exact plan; never dispatches or creates a task."""
    try:
        candidate = Plan.model_validate(proposal)
        trusted = plan_command(command)
    except (ValidationError, UnsupportedCommand):
        raise CloudDenied("Proposal not grounded in supported command.") from None
    if candidate != trusted:
        raise CloudDenied("Proposal differs from trusted command.")
    return trusted


class GroqLab:
    """Fixed model/path; one attempt, bounded output and local admission before HTTP."""

    def __init__(self, *, credential: str, ledger: QuotaLedger, transport: httpx.MockTransport):
        self._key = _secret(credential)
        self._ledger = ledger
        self._client = _client(transport)
        self._flight = threading.Lock()

    def close(self):
        self._client.close()

    def chat(self, data: ChatRequest) -> ChatAnswer:
        # Revalidation protects callers bypassing model initialization via model_construct.
        try:
            data = ChatRequest.model_validate(data.model_dump())
        except ValidationError:
            raise CloudDenied("Explicit synthetic external-data consent required.") from None
        if type(data.consent_external) is not bool or data.consent_external is not True \
                or type(data.synthetic_only) is not bool or data.synthetic_only is not True:
            raise CloudDenied("Explicit synthetic external-data consent required.")
        if not data.message.strip():
            raise CloudDenied("Empty chat message.")
        body = {
            "model": GROQ_MODEL, "messages": [
                {"role": "system", "content": _SYSTEM},
                {"role": "user", "content": data.message},
            ],
            "max_completion_tokens": MAX_COMPLETION, "temperature": 0,
            "stream": False,
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "chat_answer", "strict": True,
                "schema": {"type": "object", "properties": {"answer": {"type": "string"}},
                           "required": ["answer"], "additionalProperties": False}}},
        }
        # Byte-based conservative local units, not provider-token accounting or price proof.
        units = len(json.dumps(body, ensure_ascii=False).encode("utf-8")) + MAX_COMPLETION
        if not self._flight.acquire(blocking=False):
            raise CloudDenied("Another chat request is in progress.")
        try:
            self._ledger.reserve(units)
            raw = _request(self._client, "POST", GROQ_URL,
                           headers={"Authorization": "Bearer " + self._key}, json=body)
            if not isinstance(raw, dict) or raw.get("model") != GROQ_MODEL:
                raise CloudDenied("Unexpected provider model.")
            try:
                choices = raw["choices"]
                if not isinstance(choices, list) or len(choices) != 1:
                    raise ValueError
                choice = choices[0]
                msg = choice["message"]
                if (choice["finish_reason"] != "stop" or msg.get("role") != "assistant"
                        or msg.get("tool_calls") or msg.get("function_call") or msg.get("refusal")
                        or not isinstance(msg.get("content"), str)):
                    raise ValueError
                result = ChatAnswer.model_validate(_decode(msg["content"]))
                if not result.answer.strip():
                    raise ValueError
                return result
            except (KeyError, TypeError, AttributeError, ValueError, ValidationError):
                raise CloudDenied("Invalid or incomplete chat response.") from None
        except QuotaDenied:
            raise CloudDenied("Development admission denied.") from None
        finally:
            self._flight.release()


class SupabaseLab:
    """User-scoped Auth and fixed enum preference API; no service-role key, no raw memory."""

    def __init__(self, *, project_ref: str, publishable_key: str, owner_id: str,
                 transport: httpx.MockTransport):
        if not re.fullmatch(r"[a-z0-9]{20}", project_ref):
            raise CloudDenied("Invalid project reference.")
        if not publishable_key.startswith("sb_publishable_"):
            raise CloudDenied("Only publishable client keys accepted.")
        self._key = _secret(publishable_key)
        self._owner = _uuid(owner_id)
        self._base = f"https://{project_ref}.supabase.co"
        self._client = _client(transport)

    def close(self):
        self._client.close()

    def _authenticated(self, token):
        headers = {"apikey": self._key, "Authorization": "Bearer " + _secret(token)}
        raw = _request(self._client, "GET", self._base + "/auth/v1/user", headers=headers)
        if not isinstance(raw, dict) or _uuid(raw.get("id")) != self._owner:
            raise CloudDenied("Account not authorized.")
        return headers

    def _rows(self, raw):
        if not isinstance(raw, list) or len(raw) > 2:
            raise CloudDenied("Invalid preference response.")
        result = []
        try:
            for row in raw:
                if not isinstance(row, dict) or set(row) != {"owner_id", "key", "value"} \
                        or _uuid(row["owner_id"]) != self._owner:
                    raise CloudDenied("Invalid preference scope.")
                result.append(Preference(key=row["key"], value=row["value"]).checked())
        except (ValidationError, KeyError):
            raise CloudDenied("Invalid preference response.") from None
        if len({pref.key for pref in result}) != len(result):
            raise CloudDenied("Duplicate preference rows.")
        return result

    def list_preferences(self, token: str):
        headers = self._authenticated(token)
        return self._rows(_request(self._client, "GET", self._base + "/rest/v1/sunday_preferences",
            headers=headers, params={"select": "owner_id,key,value", "owner_id": "eq." + self._owner}))

    def put_preference(self, token: str, preference: Preference, *, consent_store: bool):
        if consent_store is not True:
            raise CloudDenied("Explicit preference storage consent required.")
        try:
            preference = Preference.model_validate(preference.model_dump()).checked()
        except ValidationError:
            raise CloudDenied("Invalid preference.") from None
        headers = self._authenticated(token)
        headers["Prefer"] = "resolution=merge-duplicates,return=representation"
        rows = self._rows(_request(self._client, "POST", self._base + "/rest/v1/sunday_preferences",
            headers=headers, expected=(200, 201), params={"on_conflict": "owner_id,key"},
            json={"owner_id": self._owner, **preference.model_dump()}))
        if rows != [preference]:
            raise CloudDenied("Preference write unverified.")
        return rows[0]

    def delete_preference(self, token: str, key: Literal["language", "theme"]):
        if key not in ("language", "theme"):
            raise CloudDenied("Invalid preference key.")
        headers = self._authenticated(token)
        headers["Prefer"] = "return=representation"
        rows = self._rows(_request(self._client, "DELETE", self._base + "/rest/v1/sunday_preferences",
            headers=headers, params={"owner_id": "eq." + self._owner, "key": "eq." + key}))
        if any(p.key != key for p in rows):
            raise CloudDenied("Preference deletion unverified.")
        # Empty means already absent; check independently, never retry deletion.
        if any(p.key == key for p in self.list_preferences(token)):
            raise CloudDenied("Preference deletion unverified.")
