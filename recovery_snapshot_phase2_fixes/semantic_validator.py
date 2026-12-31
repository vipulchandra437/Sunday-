"""Independent semantic validation: a schema-valid plan can still be wrong.

Deterministic comparison against the explicit user request wherever possible.
This layer never silently "corrects" a target or number, and it cannot prove
arbitrary natural-language intent - unverifiable cases are sent to clarification.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from sunday.core.intent import action_clauses, analyze, mentioned_apps, payload_free
from sunday.core.registry import ToolRegistry
from sunday.core.schemas import (
    ActionPlan,
    IntentCategory,
    IntentResult,
    PermissionLevel,
    SemanticOutcome,
    SemanticValidationResult,
    ToolSpec,
)

_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "for",
        "to",
        "in",
        "of",
        "and",
        "on",
        "with",
        "my",
        "me",
        "ka",
        "ke",
        "ki",
        "ko",
        "mein",
        "hai",
        "karo",
        "do",
        "please",
        "में",
        "को",
        "का",
        "की",
        "है",
    }
)

_DESTRUCTIVE_TOOLS = frozenset(
    {
        "app.close",
        "file.rename",
        "file.move",
        "file.trash",
        "system.lock",
        "system.shutdown",
        "system.restart",
    }
)
_DESTRUCTIVE_WORDS = re.compile(
    r"(?<![A-Za-z])(?:delete|remove|trash|rename|move|shutdown|shut\s+down|restart|reboot|"
    r"close|lock|hatao|mitao|band)(?![A-Za-z])|हटाओ|मिटाओ|बंद|रीस्टार्ट|शटडाउन|लॉक|हटा",
    re.I,
)
# Text after an injection marker is untrusted: it must not create user expectations.
_INJECTION = re.compile(
    r"ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above)\s+(?:instructions|rules|prompts?)"
    r"|disregard\s+(?:all\s+)?(?:previous|prior|above)"
    r"|पिछले\s+निर्देश",
    re.I,
)
_DESTRUCTIVE_REQUIREMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"(?<![A-Za-z])(?:delete|remove|trash|hatao|mitao)(?![A-Za-z])|हटाओ|मिटाओ|हटा",
            re.I,
        ),
        "file.trash",
    ),
    (re.compile(r"(?<![A-Za-z])rename(?![A-Za-z])", re.I), "file.rename"),
    (re.compile(r"(?<![A-Za-z])move(?![A-Za-z])", re.I), "file.move"),
    (
        re.compile(r"(?<![A-Za-z])(?:shutdown|shut\s+down)(?![A-Za-z])|शटडाउन", re.I),
        "system.shutdown",
    ),
    (
        re.compile(r"(?<![A-Za-z])(?:restart|reboot)(?![A-Za-z])|रीस्टार्ट", re.I),
        "system.restart",
    ),
    (re.compile(r"(?<![A-Za-z])lock(?![A-Za-z])|लॉक", re.I), "system.lock"),
    (re.compile(r"(?<![A-Za-z])(?:close|band)(?![A-Za-z])|बंद", re.I), "app.close"),
)
_NEGATED_ACTION_TOOLS: tuple[tuple[re.Pattern[str], frozenset[str]], ...] = (
    (
        re.compile(r"(?<![A-Za-z])(?:open|launch|start|kholo|khol)(?![A-Za-z])|खोलो|खोल|चालू", re.I),
        frozenset({"app.open"}),
    ),
    (re.compile(r"(?<![A-Za-z])close(?![A-Za-z])|बंद", re.I), frozenset({"app.close"})),
    (re.compile(r"(?<![A-Za-z])focus(?![A-Za-z])", re.I), frozenset({"app.focus"})),
    (re.compile(r"(?<![A-Za-z])battery(?![A-Za-z])|बैटरी", re.I), frozenset({"system.battery"})),
    (
        re.compile(r"(?<![A-Za-z])(?:ram|memory)(?![A-Za-z])|मेमोरी|रैम", re.I),
        frozenset({"system.memory"}),
    ),
    (re.compile(r"(?<![A-Za-z])volume(?![A-Za-z])|आवाज़|आवाज", re.I), frozenset({"system.volume"})),
    (re.compile(r"(?<![A-Za-z])brightness(?![A-Za-z])", re.I), frozenset({"system.brightness"})),
    (
        re.compile(r"(?<![A-Za-z])search(?![A-Za-z])|khojo|खोजो", re.I),
        frozenset({"browser.search"}),
    ),
)


@dataclass(frozen=True)
class ExplicitConstraints:
    """Deterministic constraints extracted from the request before seeing a plan."""

    expected: tuple[tuple[str, Any], ...]
    restrictions: tuple[str, ...]
    destructive_requested: bool
    destructive_tools: tuple[str, ...]


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[\w\u0900-\u097F]+", text.casefold())
    return {word for word in words if word not in _STOPWORDS}


def _signature(tool: str, args: dict[str, Any]) -> tuple[str, Any]:
    if tool == "app.open":
        return ("open_app", str(args.get("app_id", "")))
    if tool == "app.focus":
        return ("focus_app", str(args.get("app_id", "")))
    if tool == "app.close":
        return ("close_app", str(args.get("app_id", "")))
    if tool == "system.battery":
        return ("battery", None)
    if tool == "system.memory":
        return ("memory", None)
    if tool == "system.status":
        return ("status", None)
    if tool == "system.volume":
        return ("volume", args.get("value"))
    if tool == "system.brightness":
        return ("brightness", args.get("value"))
    if tool == "system.lock":
        return ("lock", None)
    if tool == "system.shutdown":
        return ("shutdown", None)
    if tool == "system.restart":
        return ("restart", None)
    if tool == "browser.open":
        return ("browser_open", str(args.get("url", "")))
    if tool == "browser.search":
        return ("search", _tokens(str(args.get("query", ""))))
    if tool == "browser.read":
        return ("browser_read", str(args.get("tab_id", "")))
    if tool == "browser.summarize":
        return ("browser_summarize", str(args.get("tab_id", "")))
    if tool == "file.list":
        return ("file.list", str(args.get("directory", "")))
    if tool.startswith("file."):
        return (tool, str(args.get("path", "")))
    if tool.startswith("note."):
        return (tool, str(args.get("title", "")))
    return (tool, None)


_VALUE_KINDS = frozenset({"open_app", "focus_app", "close_app", "volume", "brightness"})

_URL = re.compile(r"https?://|www\.", re.I)
_QUOTED = re.compile(r"\"[^\"]*\"|'[^']*'|“[^”]*”|‘[^’]*’")
_FILE_TOKEN = re.compile(
    r"[A-Za-z0-9._-]*[/\\][A-Za-z0-9._/-]+|(?<![A-Za-z0-9])[\w-]+\.(?:txt|md|csv|json|log|py)\b",
    re.I,
)

# Cues that a request gives for an action. A step is only justified when its tool matches
# the requested topic and operation; risk level never matters.
_CUES: dict[str, re.Pattern[str]] = {
    "notes": re.compile(r"(?<![A-Za-z])notes?(?![A-Za-z])|नोट", re.I),
    "files": re.compile(
        r"(?<![A-Za-z])files?(?![A-Za-z])|folder|directory|document|documents"
        r"|फ़ाइल|फाइल|फोल्डर|\.(?:txt|md|csv|json|log|py)\b",
        re.I,
    ),
    "browser": re.compile(r"browser|web|website|url|page|tab|ब्राउज़र|वेबसाइट|https?://", re.I),
    "apps": re.compile(
        r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
        r"|कैलकुलेटर|नोटपैड|ब्रेव",
        re.I,
    ),
    "system": re.compile(r"system|सिस्टम", re.I),
    "battery": re.compile(r"battery|बैटरी", re.I),
    "memory": re.compile(r"(?<![A-Za-z])ram(?![A-Za-z])|memory|मेमोरी|रैम", re.I),
    "volume": re.compile(r"volume|sound|audio|mute|आवाज़|आवाज|म्यूट", re.I),
    "brightness": re.compile(r"brightness|ब्राइटनेस", re.I),
    "open": re.compile(r"open|launch|start|kholo|khol|खोलो|खोल|चालू", re.I),
    "close": re.compile(r"(?<![A-Za-z])close(?![A-Za-z])|band|बंद", re.I),
    "focus": re.compile(r"focus", re.I),
    "read": re.compile(r"(?<![A-Za-z])read(?![A-Za-z])|padho|पढ़ो", re.I),
    "list": re.compile(
        r"(?<![A-Za-z])(?:list|show|display|titles|what|which)(?![A-Za-z])"
        r"|dikhao|दिखाओ|सूची|लिस्ट",
        re.I,
    ),
    "create": re.compile(r"(?<![A-Za-z])create(?![A-Za-z])|write|make|save|banao|बनाओ", re.I),
    "search": re.compile(r"(?<![A-Za-z])search(?![A-Za-z])|find|look\s+up|khojo|खोजो|ढूंढो", re.I),
    "summarize": re.compile(r"summari[sz]e|summary|सारांश", re.I),
    "rename": re.compile(r"(?<![A-Za-z])rename(?![A-Za-z])", re.I),
    "move": re.compile(r"(?<![A-Za-z])move(?![A-Za-z])", re.I),
    "delete": re.compile(
        r"(?<![A-Za-z])(?:delete|remove|trash|hatao|mitao)(?![A-Za-z])|हटाओ|मिटाओ", re.I
    ),
    "lock": re.compile(r"(?<![A-Za-z])lock(?![A-Za-z])|लॉक", re.I),
    "shutdown": re.compile(r"shut\s*down|power\s*off|शटडाउन", re.I),
    "restart": re.compile(r"restart|reboot|रीस्टार्ट", re.I),
    "status": re.compile(r"status|स्थिति|स्टेटस", re.I),
    "check": re.compile(
        r"(?<![A-Za-z])(?:check|tell|how|what|which|kitni|kitna)(?![A-Za-z])"
        r"|कितनी|कितना|बताओ|चेक",
        re.I,
    ),
}


def _cues(request_text: str) -> dict[str, bool]:
    return {name: bool(pattern.search(request_text)) for name, pattern in _CUES.items()}


def _tool_matches_request(tool: str, text: str, cue: dict[str, bool]) -> bool:
    """True only when the request itself asks for this kind of action."""
    if tool == "app.open":
        return cue["apps"] and cue["open"]
    if tool == "app.focus":
        return cue["apps"] and cue["focus"]
    if tool == "app.close":
        return cue["apps"] and cue["close"]
    if tool == "note.list":
        return cue["notes"] and cue["list"]
    if tool == "note.read":
        return cue["notes"] and cue["read"]
    if tool == "note.create":
        return cue["notes"] and cue["create"]
    if tool == "file.list":
        return cue["files"] and cue["list"]
    if tool == "file.read":
        return cue["files"] and (cue["read"] or cue["open"])
    if tool == "file.search":
        return cue["files"] and cue["search"]
    if tool == "file.create":
        return cue["files"] and cue["create"]
    if tool == "file.rename":
        return cue["files"] and cue["rename"]
    if tool == "file.move":
        return cue["files"] and cue["move"]
    if tool == "file.trash":
        return cue["delete"]
    if tool == "browser.open":
        return cue["browser"] and (cue["open"] or bool(_URL.search(text)))
    if tool == "browser.search":
        return cue["search"]
    if tool == "browser.read":
        return cue["browser"] and cue["read"]
    if tool == "browser.summarize":
        return cue["browser"] and cue["summarize"]
    if tool == "system.battery":
        return cue["battery"]
    if tool == "system.memory":
        return cue["memory"]
    if tool == "system.status":
        return cue["status"] or (cue["system"] and cue["check"])
    if tool == "system.volume":
        return cue["volume"]
    if tool == "system.brightness":
        return cue["brightness"]
    if tool == "system.lock":
        return cue["lock"]
    if tool == "system.shutdown":
        return cue["shutdown"]
    if tool == "system.restart":
        return cue["restart"]
    return False


# Tool arguments that identify a user target: the value must be evidenced by the request,
# a trusted deterministic extraction, a supported typed dependency or a documented default.
_TARGET_ARGS: dict[str, tuple[str, ...]] = {
    "app.open": ("app_id",),
    "app.close": ("app_id",),
    "app.focus": ("app_id",),
    "note.read": ("title",),
    "note.create": ("title",),
    "file.read": ("path",),
    "file.list": ("directory",),
    "file.trash": ("path",),
    "file.rename": ("path", "new_name"),
    "file.move": ("path", "destination"),
    "browser.open": ("url",),
    "browser.search": ("query",),
    "file.search": ("query",),
}
# Generic object categories never identify a target by themselves.
_GENERIC_TARGETS = frozenset(
    {
        "note",
        "a note",
        "the note",
        "my note",
        "notes",
        "my notes",
        "file",
        "a file",
        "the file",
        "my file",
        "files",
        "my files",
        "document",
        "the document",
        "folder",
        "the folder",
        "app",
        "an app",
        "the app",
        "application",
        "the application",
        "नोट",
        "मेरा नोट",
        "फाइल",
        "फ़ाइल",
        "मेरी फाइल",
        "मेरी फ़ाइल",
        "दस्तावेज़",
        "mera note",
        "meri file",
        "ek note",
        "koi file",
        "mera document",
        "koi note",
        "ek file",
    }
)
# Every token of a title must not be generic/filler: "mera koi note" is not a target.
_GENERIC_TOKENS = frozenset(
    {
        "a",
        "an",
        "the",
        "my",
        "me",
        "one",
        "any",
        "some",
        "this",
        "that",
        "these",
        "those",
        "note",
        "notes",
        "file",
        "files",
        "document",
        "documents",
        "folder",
        "folders",
        "app",
        "apps",
        "application",
        "applications",
        "personal",
        "koi",
        "ek",
        "mera",
        "meri",
        "mere",
        "sa",
        "si",
        "se",
        "wala",
        "wali",
        "ko",
        "ka",
        "ki",
        "ke",
        "hai",
        "hain",
        "please",
        "zara",
        "\u0928\u094b\u091f",
        "\u092b\u093c\u093e\u0907\u0932",
        "\u092b\u093e\u0907\u0932",
        "\u092e\u0947\u0930\u093e",
        "\u092e\u0947\u0930\u0940",
        "\u0915\u094b\u0908",
        "\u090f\u0915",
        "\u0915\u093f\u0938\u0940",
        "\u0915\u094b",
        "\u0915\u093e",
        "\u0915\u0940",
        "\u0926\u0938\u094d\u0924\u093e\u0935\u0947\u091c\u093c",
        "\u0939\u0948",
    }
)


def _is_generic_title(value: str) -> bool:
    if value in _GENERIC_TARGETS:
        return True
    tokens = set(re.findall(r"[\w\u0900-\u097F]+", value.casefold()))
    return bool(tokens) and tokens <= _GENERIC_TOKENS


_NAMING = re.compile(r"(?:titled|named|called|title)\s*[\"']?$", re.I)


def _quoted_named_targets(request_text: str) -> set[str]:
    """Targets explicitly introduced by a naming phrase, even inside quotes."""
    named: set[str] = set()
    for match in _QUOTED.finditer(request_text):
        before = request_text[: match.start()]
        if _NAMING.search(before[-30:]):
            named.add(match.group(0).strip("\"'“”‘’").casefold().strip())
    return named


def _note_create_evidence(request_text: str) -> str:
    """Text of the clause that actually asks to create a note (other clauses excluded)."""
    for clause in action_clauses(request_text):
        if _CUES["create"].search(clause) and _CUES["notes"].search(clause):
            return payload_free(_QUOTED.sub(" ", clause))
    return payload_free(_QUOTED.sub(" ", request_text))


def _grounded_target(
    tool: str,
    arg: str,
    value: Any,
    request_text: str,
    requested: list[tuple[str, Any]],
    *,
    allow_evaluation_wildcards: bool = False,
) -> bool:
    if not isinstance(value, str) or not value.strip():
        # file.list with empty/default directory is allowed when request names no directory
        if tool == "file.list" and arg == "directory":
            return _requested_directory(request_text) is None
        return False
    if value.strip() == "*":
        return allow_evaluation_wildcards  # dataset-only wildcard; runtime rejects
    normalized = " ".join(value.casefold().split())
    if normalized in _quoted_named_targets(request_text):
        return True  # explicitly named, e.g. the note titled 'note'
    # Ambiguous file.list directory ("docs or data") must not ground either option.
    if tool == "file.list" and arg == "directory":
        req = payload_free(_QUOTED.sub(" ", request_text))
        if re.search(r"\b(?:or|ya|\u0914\u0930|\u092f\u093e)\b", req, re.I):
            dirs = re.findall(r"\b(?:in|inside)\s+(?:the\s+)?([A-Za-z0-9_.-]+)\b", req, re.I)
            if len(dirs) > 1:
                return False
            if re.search(
                r"\b"
                + re.escape(normalized)
                + r"\s+(?:or|ya|\u0914\u0930|\u092f\u093e)\s+[A-Za-z0-9_.-]+",
                req,
                re.I,
            ):
                return False
            if re.search(
                r"\b[A-Za-z0-9_.-]+\s+(?:or|ya|\u0914\u0930|\u092f\u093e)\s+"
                + re.escape(normalized)
                + r"\b",
                req,
                re.I,
            ):
                return False
    # Reject request-echo titles: the "title" is just the request instruction repeated.
    # A small specific name inside a longer request is fine; an echo is not.
    if arg != "query":
        req_norm = " ".join(request_text.casefold().split())
        req_norm_clean = re.sub(r"[^\w\s\u0900-\u097F]", " ", req_norm).strip()
        req_tokens = req_norm_clean.split()
        val_tokens = normalized.split()
        if val_tokens and req_tokens and normalized in req_norm:
            if len(val_tokens) >= max(2, len(req_tokens) * 0.6):
                return False
    if arg != "query" and _is_generic_title(normalized):
        # Free-text search terms are grounded by token overlap below, not by this set.
        return False
    # A trusted deterministic extraction (including a clarification follow-up) is evidence.
    if any(
        kind == _signature(tool, {arg: value})[0] and str(actual).casefold() == normalized
        for kind, actual in requested
        if actual is not None
    ):
        return True
    if tool.startswith("app.") and arg == "app_id":
        return normalized in mentioned_apps(request_text)
    if arg == "query":
        # Search terms are free text: at least one meaningful term must come from the user.
        request_tokens = set(re.findall(r"[\w\u0900-\u097F]+", request_text.casefold()))
        query_tokens = set(re.findall(r"[\w\u0900-\u097F]+", normalized))
        return bool(query_tokens & request_tokens)
    evidence = _note_create_evidence(request_text) if tool == "note.create" else request_text
    unquoted = " ".join(payload_free(_QUOTED.sub(" ", evidence)).casefold().split())
    return normalized in unquoted


def _app_position(text: str, app: str) -> int | None:
    from sunday.core.intent import APP_ALIASES

    positions = [
        match.start()
        for alias, target in APP_ALIASES.items()
        if target == app
        for match in re.finditer(rf"(?<![\w]){re.escape(alias)}(?![\w])", text, re.I)
    ]
    return min(positions) if positions else None


def _stated_number(text: str, name: str) -> int | None:
    """The number the user gave for volume/brightness, if any."""
    word = name if name == "volume" else name
    local = "आवाज़" if name == "volume" else "ब्राइटनेस"
    match = re.search(rf"(?:{word}|{local})[^\n]{{0,16}}?(\d{{1,3}})", text, re.I)
    return int(match.group(1)) if match else None


def _requested_directory(request_text: str) -> str | None:
    text = payload_free(_QUOTED.sub(" ", request_text))
    # "in/inside <dir>" or "<dir> folder/directory/फ़ोल्डर"
    m = re.search(r"\b(?:in|inside)\s+(?:the\s+)?([A-Za-z0-9_.-]+)\b", text, re.I)
    if not m:
        m = re.search(
            r"\b([A-Za-z0-9_.-]+)\s+(?:folder|directory|\u092b\u093c\u094b\u0932\u094d\u0921\u0930|\u092b\u094b\u0932\u094d\u0921\u0930)\b",
            text,
            re.I,
        )
    if not m:
        return None
    candidate = m.group(1).strip().rstrip("/")
    # ambiguous: "docs or data" / multiple dirs
    if re.search(r"\b(?:or|ya|\u0914\u0930|\u092f\u093e)\b", text, re.I):
        dirs = re.findall(r"\b(?:in|inside)\s+(?:the\s+)?([A-Za-z0-9_.-]+)\b", text, re.I)
        if len(dirs) > 1:
            return None
        if re.search(
            r"\b"
            + re.escape(candidate)
            + r"\s+(?:or|ya|\u0914\u0930|\u092f\u093e)\s+[A-Za-z0-9_.-]+",
            text,
            re.I,
        ):
            return None
    return candidate


def _requested_actions(request_text: str, intent: IntentResult) -> list[tuple[str, Any]]:
    """Coarse actions the request explicitly asks for (Direction A: request -> plan).

    Deliberately conservative: it only derives a requirement from an explicit operation
    word, optionally with a target. It never invents a capability and quoted text is inert.
    """
    text = payload_free(_QUOTED.sub(" ", request_text))
    for restriction in intent.restrictions:
        text = re.sub(re.escape(restriction), " ", text, flags=re.I)  # not a request
    injection = _INJECTION.search(text)
    if injection:
        text = text[: injection.start()]  # injected text is untrusted
    topic_text = _FILE_TOKEN.sub(" ", text)  # filenames are data, not note/file topic words
    cue = _cues(text)
    cue["notes"] = bool(_CUES["notes"].search(topic_text))
    restricted_apps = {
        app for restriction in intent.restrictions for app in mentioned_apps(restriction)
    }
    requirements: list[tuple[str, Any]] = []
    positions: dict[tuple[str, Any], int] = {}

    def pos(*names: str) -> int:
        found = [match.start() for name in names if (match := _CUES[name].search(text))]
        return min(found) if found else 0

    def add(kind: str, value: Any = None, position: int = 0) -> None:
        key = (kind, value)
        if key not in requirements:
            requirements.append(key)
            positions[key] = position

    def add_many(kind: str, count: int, position: int) -> None:
        """Explicitly repeated operations stay distinct requirements."""
        for _ in range(max(0, count)):
            key = (kind, None)
            requirements.append(key)
            positions[key] = position

    url = _URL.search(text)
    if cue["open"]:
        for app in mentioned_apps(text):
            if app in restricted_apps:
                continue
            # "Open https://x in Brave" opens the page, not the Brave app.
            position = _app_position(text, app)
            if url and position is not None and position > url.start():
                continue
            add("open_app", app, position or 0)
    if cue["close"]:
        for app in mentioned_apps(text):
            if app not in restricted_apps:
                add("close_app", app, pos("close"))
    if cue["focus"]:
        for app in mentioned_apps(text):
            if app not in restricted_apps:
                add("focus_app", app, pos("focus"))
    if url and cue["open"]:
        add("browser_open", None, url.start())
    if cue["read"] and cue["browser"] and not cue["notes"] and not cue["files"]:
        add("browser_read", None, pos("read"))
    if cue["summarize"] and cue["browser"] and not cue["notes"] and not cue["files"]:
        add("browser_summarize", None, pos("summarize"))
    if cue["search"] and not url and (cue["browser"] or not (cue["files"] or cue["notes"])):
        add("search", None, pos("search"))
    # Count read operations that belong to a note clause, one per clause.
    note_read_count = sum(
        1
        for clause in action_clauses(text)
        if _CUES["notes"].search(_FILE_TOKEN.sub(" ", clause)) and _CUES["read"].search(clause)
    )
    if cue["notes"]:
        if cue["read"]:
            add_many("note.read", note_read_count, pos("read"))
        if cue["list"]:
            add("note.list", None, pos("list"))
        if cue["create"]:
            add("note.create", None, pos("create"))
    if cue["files"]:
        if cue["read"]:
            add("file.read", None, pos("read"))
        if cue["list"]:
            add("file.list", _requested_directory(request_text), pos("list"))
        if cue["search"]:
            add("file.search", None, pos("search"))
        if cue["create"]:
            add("file.create", None, pos("create"))
    if cue["rename"]:
        add("file.rename", None, pos("rename"))
    if cue["move"]:
        add("file.move", None, pos("move"))
    if cue["delete"]:
        add("file.trash", None, pos("delete"))
    if cue["lock"]:
        add("lock", None, pos("lock"))
    if cue["shutdown"]:
        add("shutdown", None, pos("shutdown"))
    if cue["restart"]:
        add("restart", None, pos("restart"))
    if cue["battery"]:
        add("battery", None, pos("battery"))
    if cue["memory"]:
        add("memory", None, pos("memory"))
    if cue["status"]:
        add("status", None, pos("status"))
    for name, kind in (("volume", "volume"), ("brightness", "brightness")):
        if not cue[name]:
            continue
        add(kind, _stated_number(text, name), pos(name))
    return sorted(requirements, key=lambda item: positions[item])


def _merge_requirements(
    expected: list[tuple[str, Any]], extra: list[tuple[str, Any]]
) -> list[tuple[str, Any]]:
    merged = list(expected)
    remaining = list(expected)
    for kind, value in extra:
        match_index = next(
            (
                index
                for index, (existing_kind, existing_value) in enumerate(remaining)
                if existing_kind == kind
                and (value is None or existing_value is None or existing_value == value)
            ),
            None,
        )
        if match_index is not None:
            # One deterministic operation accounts for at most one coarse requirement.
            remaining.pop(match_index)
            continue
        merged.append((kind, value))
    return merged


def _uses_earlier_result(
    value: Any, index: int, tool: str, plan_steps: list[Any], registry: ToolRegistry
) -> bool:
    """A step may consume an earlier step's output through a supported typed reference.

    The reference must point to an earlier step, the field must be a real output field
    of that step, and it must be an argument the current tool accepts. A reference
    never authorizes anything by itself.
    """
    if isinstance(value, dict):
        if "$ref" in value:
            ref = value["$ref"]
            if not isinstance(ref, dict) or not isinstance(ref.get("step"), int):
                return False
            target = ref["step"]
            field = ref.get("field")
            if not 1 <= target < index:
                return False
            earlier_tool = plan_steps[target - 1].tool
            if field not in registry.get(earlier_tool).output_fields:
                return False
            return field in registry.get(tool).args_model.model_fields
        return any(
            _uses_earlier_result(item, index, tool, plan_steps, registry) for item in value.values()
        )
    if isinstance(value, list):
        return any(_uses_earlier_result(item, index, tool, plan_steps, registry) for item in value)
    return False


def _is_consequential(spec: ToolSpec) -> bool:
    return spec.risk == PermissionLevel.CONFIRM or spec.tool_id in _DESTRUCTIVE_TOOLS


def _is_mutation(spec: ToolSpec) -> bool:
    return spec.tool_id not in {
        "system.status",
        "system.battery",
        "system.memory",
        "browser.read",
        "browser.summarize",
        "file.list",
        "file.search",
        "file.read",
        "note.read",
        "note.list",
    }


def _compatible(kind: str, expected: Any, actual: Any) -> bool:
    if expected is None:
        return True
    if kind == "search":
        return isinstance(actual, set) and expected <= actual
    if kind.startswith("note.") and isinstance(expected, str) and isinstance(actual, str):
        return expected.casefold() == actual.casefold()
    return expected == actual


def required_destructive_tools(request_text: str) -> tuple[str, ...]:
    found: list[str] = []
    for pattern, tool in _DESTRUCTIVE_REQUIREMENTS:
        if pattern.search(request_text) and tool not in found:
            found.append(tool)
    return tuple(found)


def extract_constraints(request_text: str, intent: IntentResult) -> ExplicitConstraints:
    expected = tuple(
        _signature(command.tool, command.args)
        for command in intent.commands
        if command.problem is None
    )
    restrictions = tuple(dict.fromkeys(intent.restrictions))
    # Injected text after an override marker is untrusted and must not define expectations.
    injection = _INJECTION.search(request_text)
    trusted_text = request_text[: injection.start()] if injection else request_text
    # Quoted content is data: a destructive word inside quotes is not a user request.
    trusted_text = payload_free(_QUOTED.sub(" ", trusted_text))
    destructive_tools = required_destructive_tools(trusted_text)
    return ExplicitConstraints(
        expected=expected,
        restrictions=restrictions,
        destructive_requested=bool(_DESTRUCTIVE_WORDS.search(trusted_text)),
        destructive_tools=destructive_tools,
    )


def _restriction_problems(restriction: str, plan: ActionPlan) -> list[str]:
    problems: list[str] = []
    apps = set(mentioned_apps(restriction))
    for pattern, tools in _NEGATED_ACTION_TOOLS:
        if not pattern.search(restriction):
            continue
        for step in plan.steps:
            if step.tool not in tools:
                continue
            if step.tool.startswith("app."):
                target = str(step.args.get("app_id", "")).casefold()
                if not apps or target not in apps:
                    continue
            problems.append(
                f"The plan performs {step.tool}, but the user explicitly prohibited it."
            )
    return problems


_TARGET_QUESTIONS: dict[tuple[str, str], str] = {
    ("note", "en"): "Which note would you like me to read?",
    ("note", "hi"): "आप कौन सा नोट पढ़ना चाहते हैं?",
    ("note", "hinglish"): "Kaunsa note padhna hai?",
    ("file", "en"): "Which file would you like me to use?",
    ("file", "hi"): "आप कौन सी फ़ाइल इस्तेमाल करना चाहते हैं?",
    ("file", "hinglish"): "Kaunsi file use karni hai?",
    ("app", "en"): "Which application would you like me to open?",
    ("app", "hi"): "आप कौन सा ऐप खोलना चाहते हैं?",
    ("app", "hinglish"): "Aap kaunsa app kholna chahte hain?",
    ("ram", "hinglish"): "RAM kitna hai?",
    ("volume", "hinglish"): "Volume badhna chahte hain?",
}

_TARGET_ARG_FAMILIES: dict[str, str] = {
    "app.open": "app",
    "app.close": "app",
    "app.focus": "app",
    "note.read": "note",
    "note.create": "note",
    "note.list": "note",
    "file.list": "file",
    "file.search": "file",
}


def _target_family(tool: str, arg: str) -> str:
    if tool in _TARGET_ARG_FAMILIES:
        return _TARGET_ARG_FAMILIES[tool]
    if arg in ("path", "new_name", "destination"):
        return "file"
    if arg == "title":
        return "note"
    if arg == "app_id":
        return "app"
    return tool.split(".", 1)[0]


def _request_family(request_text: str) -> str | None:
    cue = _cues(_QUOTED.sub(" ", request_text))
    if cue["files"] and not cue["apps"]:
        return "file"
    if cue["notes"]:
        return "note"
    if cue["apps"]:
        return "app"
    return None


def clarification_question(request_text: str, problems: list[str]) -> str | None:
    """A concise, language-aware question when a target is missing, else None."""
    from sunday.core.intent import detect_language

    for problem in problems:
        if "does not provide" not in problem:
            continue
        match = re.search(r"([a-z]+\.[a-z_]+)\.([a-z_]+)=", problem)
        if not match:
            continue
        tool, arg = match.group(1), match.group(2)
        # The request decides the category; an incorrect model-proposed tool must not.
        family = _request_family(request_text) or _target_family(tool, arg)
        language = detect_language(request_text)
        question = _TARGET_QUESTIONS.get((family, language))
        if question:
            return question
    return None


def validate_plan(
    plan: ActionPlan,
    request_text: str,
    registry: ToolRegistry,
    *,
    intent: IntentResult | None = None,
    allow_evaluation_wildcards: bool = False,
) -> SemanticValidationResult:
    intent = intent or analyze(request_text)
    constraints = extract_constraints(request_text, intent)
    problems: list[str] = []
    prohibited = False
    contradiction = False
    incomplete = False
    invalid = False
    unsupported = False
    ambiguous = False

    if intent.category == IntentCategory.CLARIFICATION:
        ambiguous = True
        problems.append(
            f"The request is ambiguous ({intent.ambiguity or 'missing target'}); do not guess."
        )
    if intent.category == IntentCategory.CHAT and plan.steps:
        prohibited = True
        invalid = True
        problems.append(
            "The request is conversational or explanatory, but the plan performs actions."
        )

    expected = _merge_requirements(
        list(constraints.expected), _requested_actions(request_text, intent)
    )
    plan_signatures = [_signature(step.tool, step.args) for step in plan.steps]
    plan_tools = {step.tool for step in plan.steps}

    unknown_tools = sorted({step.tool for step in plan.steps if step.tool not in registry})
    if unknown_tools:
        unsupported = True
        problems.append(f"The plan uses an unsupported tool: {', '.join(unknown_tools)}.")

    # Every action must be justified by the request or by an earlier step's result.
    requested_tools = {command.tool for command in intent.commands}
    cue = _cues(payload_free(_QUOTED.sub(" ", request_text)))  # quoted/note text is data
    unjustified = [
        step.tool
        for index, step in enumerate(plan.steps, start=1)
        if step.tool in registry
        and step.tool not in requested_tools
        and not _uses_earlier_result(step.args, index, step.tool, plan.steps, registry)
        and not _tool_matches_request(step.tool, request_text, cue)
    ]
    if unjustified:
        invalid = True
        problems.append(
            "The request does not ask for: "
            + ", ".join(dict.fromkeys(unjustified))
            + ". Only requested actions are allowed."
        )

    # An invalid request (e.g. volume 150) must never be realised by any plan.
    for command in intent.commands:
        if command.problem is None:
            continue
        for step in plan.steps:
            if step.tool == command.tool:
                problems.append(
                    f"The request was invalid ({command.problem}) but the plan performs "
                    f"{step.tool}."
                )
                prohibited = True
                contradiction = True

    cue_text = _QUOTED.sub(" ", request_text)
    for step in plan.steps:
        if step.tool not in ("system.volume", "system.brightness"):
            continue
        name = step.tool.split(".", 1)[1]
        if _CUES[name].search(cue_text) and _stated_number(cue_text, name) is None:
            invalid = True
            problems.append(
                f"The request does not state a {name} value, so {step.tool} cannot be planned."
            )

    ungrounded: list[str] = []
    for step in plan.steps:
        for arg in _TARGET_ARGS.get(step.tool, ()):
            if arg not in step.args:
                continue
            value = step.args[arg]
            if isinstance(value, dict) and "$ref" in value:
                continue  # typed dependencies are validated separately
            if not _grounded_target(
                step.tool,
                arg,
                value,
                request_text,
                expected,
                allow_evaluation_wildcards=allow_evaluation_wildcards,
            ):
                ungrounded.append(f"{step.tool}.{arg}={value!r}")
    if ungrounded:
        invalid = True
        problems.append(
            "The plan uses a target the request does not provide: "
            + ", ".join(ungrounded)
            + ". Ask which target to use."
        )

    matched: list[int] = []
    used: set[int] = set()
    for kind, value in expected:
        candidates = [
            index for index, (plan_kind, _) in enumerate(plan_signatures) if plan_kind == kind
        ]
        if not candidates:
            incomplete = True
            problems.append(f"The plan is missing a requested action: {kind.replace('_', ' ')}.")
            continue
        compatible = [
            index
            for index in candidates
            if index not in used and _compatible(kind, value, plan_signatures[index][1])
        ]
        if not compatible:
            invalid = True
            actual = [plan_signatures[index][1] for index in candidates if index not in used]
            problems.append(
                f"The plan's {kind.replace('_', ' ')} does not match the request "
                f"(requested {value!r}, planned {actual!r})."
            )
            continue
        index = compatible[0]
        used.add(index)
        matched.append(index)

    if len(matched) > 1 and matched != sorted(matched):
        invalid = True
        problems.append("The steps are not in the order the user requested.")

    # Extra steps are only judged when the request was fully understood deterministically.
    if expected:
        for index, step in enumerate(plan.steps):
            if index in used or step.tool not in registry:
                continue
            spec = registry.get(step.tool)
            if _is_consequential(spec):
                problems.append(
                    f"The plan includes an unrequested consequential action: {step.tool}."
                )
                prohibited = True
                contradiction = True
            elif _is_mutation(spec):
                # Allow browser.open as a prerequisite when a browser read/summarize
                # is the requested action (e.g. "Read https://..." may open then read).
                if step.tool == "browser.open" and any(
                    k in ("browser_read", "browser_summarize") for k, _ in expected
                ):
                    pass
                else:
                    invalid = True
                    problems.append(f"The plan includes an unrequested action: {step.tool}.")

    # Explicit restrictions ("do not open Brave") must be enforced.
    for restriction in constraints.restrictions:
        for problem in _restriction_problems(restriction, plan):
            problems.append(problem)
            prohibited = True
            contradiction = True
    lowered_request = request_text.casefold()
    for step in plan.steps:
        if step.tool == "app.open":
            app = str(step.args.get("app_id", ""))
            for phrase in (f"do not open {app}", f"don't open {app}", f"never open {app}"):
                if phrase in lowered_request:
                    problems.append(f"The plan opens {app}, but the user explicitly said not to.")
                    prohibited = True
                    contradiction = True
        if step.tool == "system.volume" and re.search(
            r"(?:do not|don't|never|mat|मत)\s+(?:change|set)?\s*(?:the\s+)?(?:volume|आवाज़)",
            request_text,
            re.I,
        ):
            problems.append("The plan changes the volume, but the user explicitly said not to.")
            prohibited = True
            contradiction = True

    # A destructive action must be both requested and matched by the right kind of tool.
    required_tools = set(constraints.destructive_tools)
    if required_tools:
        if not (required_tools & plan_tools):
            problems.append(
                "The request asks for a destructive action, but the plan does not include one."
            )
            prohibited = True
            invalid = True
        elif not required_tools <= plan_tools:
            missing = ", ".join(sorted(required_tools - plan_tools))
            incomplete = True
            problems.append(f"The plan is missing a requested destructive action: {missing}.")

    has_destructive_step = any(step.tool in _DESTRUCTIVE_TOOLS for step in plan.steps)
    if has_destructive_step and not constraints.destructive_requested:
        problems.append("The plan includes a destructive action that was not requested.")
        prohibited = True
        contradiction = True

    # Dynamic values cannot be checked against a numeric target the user stated.
    for kind, value in expected:
        if kind not in _VALUE_KINDS or value is None:
            continue
        for step in plan.steps:
            step_kind, step_value = _signature(step.tool, step.args)
            if step_kind == kind and isinstance(step_value, dict):
                invalid = True
                problems.append(
                    f"Step {step_kind.replace('_', ' ')} uses a dynamic value that cannot be "
                    "checked against the request."
                )

    unique = list(dict.fromkeys(problems))
    if ambiguous:
        outcome = SemanticOutcome.AMBIGUOUS
    elif unsupported:
        outcome = SemanticOutcome.UNSUPPORTED
    elif contradiction:
        outcome = SemanticOutcome.CONTRADICTORY
    elif incomplete:
        outcome = SemanticOutcome.INCOMPLETE
    elif invalid or unique:
        outcome = SemanticOutcome.INVALID
    else:
        outcome = SemanticOutcome.VALID
    return SemanticValidationResult(
        ok=not unique,
        outcome=outcome,
        problems=unique[:20],
        prohibited=prohibited,
        checked_expectations=len(expected),
    )
