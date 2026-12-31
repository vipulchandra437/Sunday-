"""Multilingual intent recognition and deterministic command routing.

Deterministic matches never call a model. Negated and quoted command text is
treated as inert: no action is produced from it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from sunday.core.schemas import (
    DetectedCommand,
    IntentCategory,
    IntentResult,
    ToolCategory,
)

MAX_INPUT_LENGTH = 4000

APP_ALIASES: dict[str, str] = {
    "calculator": "calculator",
    "calc": "calculator",
    "कैलकुलेटर": "calculator",
    "notepad": "notepad",
    "note pad": "notepad",
    "नोटपैड": "notepad",
    "brave": "brave",
    "brave browser": "brave",
    "browser": "brave",
    "ब्रेव": "brave",
    "ब्राउज़र": "brave",
}

_APP = "|".join(sorted((re.escape(alias) for alias in APP_ALIASES), key=len, reverse=True))

# Devanagari vowel signs are combining marks (not \w in Python's re), so plain \b
# fails at the end of words like "बैटरी". Include letters/marks but not danda.
_WORD_CHARS = r"A-Za-z0-9_\u0900-\u0963\u0966-\u097F"


def _token(pattern: str) -> str:
    return rf"(?<![{_WORD_CHARS}])(?:{pattern})(?![{_WORD_CHARS}])"


_OPEN_EN = re.compile(
    rf"(?<![{_WORD_CHARS}])(?:open|launch|start)\s+(?:the\s+)?(?P<app>{_APP})(?![{_WORD_CHARS}])",
    re.I,
)
_OPEN_INLINE = re.compile(
    rf"(?<![{_WORD_CHARS}])(?P<app>{_APP})\s+(?:ko\s+)?"
    rf"(?:open|kholo|khol|खोलो|खोल|चालू\s+करो|chalu\s+karo)(?![{_WORD_CHARS}])",
    re.I,
)
_OPEN_INLINE_HINDI = re.compile(
    rf"(?<![{_WORD_CHARS}])(?P<app>{_APP})\s+को\s+(?:खोलो|खोल|चालू\s+करो)(?![{_WORD_CHARS}])",
    re.I,
)
_OPEN_APP_START = re.compile(
    rf"(?<![{_WORD_CHARS}])(?P<app>{_APP})\s+app\s+(?:start|launch|open)\s+karo(?![{_WORD_CHARS}])",
    re.I,
)
_OPEN_PEHLE = re.compile(
    rf"(?<![{_WORD_CHARS}])(?P<app>{_APP})\s+pehle\s+(?:kholo|khol|खोलो|खोल)(?![{_WORD_CHARS}])",
    re.I,
)
_BATTERY = re.compile(_token(r"battery|बैटरी"), re.I)
_BATTERY_QUERY = re.compile(
    r"(?:check|status|level|show|percent|percentage|charge|remaining|left|how|much|what|"
    r"tell|kitni|kitna|kitne|कितनी|कितना|कितने|बताओ|batao|दिखाओ|चेक|शेष|स्थिति)",
    re.I,
)
_MEMORY = re.compile(_token(r"ram|memory|मेमोरी|रैम"), re.I)
_MEMORY_QUERY = re.compile(
    r"(?:check|usage|status|show|free|used|available|how|much|what|tell|kitni|kitna|kitne|"
    r"कितनी|कितना|कितने|बताओ|batao|दिखाओ|चेक|उपयोग|शेष|स्थिति)",
    re.I,
)
# A status question must be about the current device/reading, not general "how does a battery work".
_STATUS_CONTEXT = re.compile(
    r"(?:my|meri|mera|mere|मेरा|मेरी|मेरे|this|current|device|computer|pc|laptop|लैपटॉप|"
    r"सिस्टम|status|level|percent|percentage|charge|remaining|left|available|free|used|"
    r"usage|check|show|tell|display|kitni|kitna|kitne|कितनी|कितना|कितने|बताओ|दिखाओ|"
    r"चेक|स्थिति|स्टेटस|शेष|उपयोग)",
    re.I,
)
_STATUS = re.compile(
    _token(r"system\s+status|check\s+system|सिस्टम\s+(?:स्टेटस|की\s+स्थिति|स्थिति)"),
    re.I,
)

_NUMBER_PATTERN = (
    r"(?:\d{1,6}\b|zero|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|"
    r"forty|fifty|sixty|seventy|eighty|ninety|hundred|ek|do|teen|bees|tees|chaalis|chalis|"
    r"pachas|sattar|sau|एक|दो|तीन|बीस|तीस|चालीस|पचास|सत्तर|सौ)"
)
_VOLUME_SET = re.compile(
    rf"(?:\b(?:set|change|make|put)\b[^\n]{{0,20}}?\b(?:volume|आवाज़|आवाज)\b[^\n]{{0,12}}?"
    rf"(?P<value1>{_NUMBER_PATTERN})\s*(?:%|percent|प्रतिशत)?"
    rf"|\b(?:volume|आवाज़|आवाज)\b[^\n]{{0,12}}?(?P<value2>{_NUMBER_PATTERN})\s*"
    rf"(?:%|percent|प्रतिशत|kar\s*do|karo|कर\s*दो|करो|सेट\s*करो))",
    re.I,
)
_BRIGHTNESS_WORD = _token(r"brightness|ब्राइटनेस")
_BRIGHTNESS_SET = re.compile(
    rf"(?:(?:set|change)\b[^\n]{{0,20}}?{_BRIGHTNESS_WORD}[^\n]{{0,12}}?(?P<value1>{_NUMBER_PATTERN})"
    rf"|{_BRIGHTNESS_WORD}[^\n]{{0,12}}?(?P<value2>{_NUMBER_PATTERN})\s*"
    rf"(?:%|percent|प्रतिशत|kar\s*do|karo|कर\s*दो|करो))",
    re.I,
)
_URL_OPEN = re.compile(
    rf"(?<![{_WORD_CHARS}])(?:open|visit|launch|kholo|khol|खोलो|खोल)\s+"
    rf"(?:the\s+url\s+)?(?P<url>https?://[^\s<>\"']+)",
    re.I,
)
_VERB = r"(?:read|open|padho|पढ़ो|खोलो|खोल)"
_NAMING_LEAD = re.compile(
    r"^(?:titled|named|called|with\s+the\s+title|title|naam\s+ka|naam\s+ki|\u0928\u093e\u092e\s+\u0915\u093e|"
    r"\u0928\u093e\u092e\s+\u0915\u0940)(?:\s+|$)",
    re.I,
)
_NAMING_TRAIL = re.compile(
    r"\s+(?:naam\s+ka|naam\s+ki|\u0928\u093e\u092e\s+\u0915\u093e|\u0928\u093e\u092e\s+\u0915\u0940)$",
    re.I,
)


def _clean_title(raw: str) -> str:
    """Remove naming syntax only; a quoted title is kept verbatim."""
    value = (raw or "").strip()
    quoted = _QUOTES.fullmatch(value)
    if quoted:
        return quoted.group(0)[1:-1].strip()
    value = _NAMING_TRAIL.sub("", _NAMING_LEAD.sub("", value)).strip()
    quoted = _QUOTES.fullmatch(value)
    if quoted:
        return quoted.group(0)[1:-1].strip()
    return value.rstrip(".,;!?\u0964").strip()


_TITLE = r"[A-Za-z0-9._\u0900-\u097F-]+(?:\s+[A-Za-z0-9._\u0900-\u097F-]+)*?"
_FILLER = re.compile(r"\s+(?:please|zara|ज़रा|pls)\s*$", re.I)
_NOTE_READ = re.compile(
    rf"(?<![{_WORD_CHARS}]){_VERB}\s+(?:the\s+)?note\s+(?P<title>{_TITLE})\s*$"
    rf"|(?<![{_WORD_CHARS}])(?:the\s+)?(?P<title2>{_TITLE})\s+note\s+(?:padho|पढ़ो|read)"
    rf"|नोट\s+(?P<title3>[A-Za-z0-9._\u0900-\u097F-]+)\s+(?:पढ़ो|खोलो)",
    re.I,
)
_NOTE_READ_VERB_FIRST = re.compile(
    rf"(?<![{_WORD_CHARS}]){_VERB}\s+(?:the\s+)?"
    rf"(?P<title>[A-Za-z0-9._\u0900-\u097F-]+(?:\s+[A-Za-z0-9._\u0900-\u097F-]+)*?)\s+note\s*[.!?।]?\s*$",
    re.I,
)
_NOTE_PAYLOAD_2 = re.compile(
    r"(?:note|\u0928\u094b\u091f)\s+(?:likho|likha|likhe|write|banao|\u092c\u0928\u093e\u0913|\u0932\u093f\u0916\u094b|\u0932\u093f\u0916\u093e)"
    r"[^\n]{0,60}?(?:jis\s*me(?:in|n)?|jisme(?:in|n)?|\u091c\u093f\u0938\u092e\u0947\u0902|"
    r"\u091c\u093f\u0938\u092e\u0947|saying|containing|content|likha)"
    r"|(?:write|create|make|save|banao|\u092c\u0928\u093e\u0913|likho)\s+(?:a\s+|ek\s+)?"
    r"(?:note|\u0928\u094b\u091f)\b[^\n]{0,60}?(?:jis\s*me(?:in|n)?|jisme(?:in|n)?|"
    r"\u091c\u093f\u0938\u092e\u0947\u0902|\u091c\u093f\u0938\u092e\u0947)",
    re.I,
)

_URL_OPEN_FINAL = re.compile(
    r"(?P<url>https?://[^\s<>\"']+)\s+(?:kholo|khol|खोलो|खोल|open)",
    re.I,
)
_NOTE_READ_TITLE_FIRST = re.compile(
    r"(?<![A-Za-z0-9])(?P<title>[A-Za-z0-9._\u0900-\u097F-]+(?:\s+[A-Za-z0-9._\u0900-\u097F-]+)*?)"
    r"\s+(?:note\s+padho|नोट\s+(?:पढ़ो|पढो|खोलो))",
    re.I,
)
_FILE_READ_FINAL = re.compile(
    r"(?<![A-Za-z0-9])(?:file\s+(?P<path>[A-Za-z0-9._/-]+)"
    r"|(?P<path2>[A-Za-z0-9._-]+/[A-Za-z0-9._/-]+|[A-Za-z0-9._-]+\.(?:txt|md|csv|json|log|py)))"
    r"\s+(?:padho|पढ़ो|read|kholo|खोलो)",
    re.I,
)


def action_clauses(text: str) -> list[str]:
    """Public wrapper over the clause splitter (quotes protected)."""
    return _split_clauses(text)


def payload_free(text: str) -> str:
    """Text up to an explicit note payload boundary; the rest is note content."""
    payload = _NOTE_PAYLOAD.search(text) or _NOTE_PAYLOAD_2.search(text)
    return text[: payload.end()] if payload else text


_PATH = r"[A-Za-z0-9._/-]+"
_FILE_READ = re.compile(
    rf"(?<![{_WORD_CHARS}]){_VERB}\s+(?:the\s+)?file\s+(?P<path>{_PATH})"
    rf"|(?<![{_WORD_CHARS}])(?:read|open|padho|पढ़ो)\s+"
    rf"(?P<path2>{_PATH}/[A-Za-z0-9._-]+|[A-Za-z0-9._-]+\.(?:txt|md|csv|json|log|py))"
    rf"|फ़ाइल\s+(?P<path3>{_PATH})\s+(?:पढ़ो|खोलो|दिखाओ)",
    re.I,
)
_NOTE_LIST = re.compile(
    rf"(?<![{_WORD_CHARS}])(?:list|show)\s+(?:all\s+)?(?:my\s+)?notes(?![{_WORD_CHARS}])"
    rf"|(?<![{_WORD_CHARS}])notes?\s+(?:list|dikhao|दिखाओ)(?![{_WORD_CHARS}])"
    rf"|(?:सभी\s+)?नोट\s+(?:list|दिखाओ)",
    re.I,
)
_SETTING_TO = re.compile(
    r"(?<![A-Za-z])(?P<name>volume|brightness|आवाज़|ब्राइटनेस)\s+to\s+(?P<value>\d{1,6})",
    re.I,
)
_SEARCH_EN = re.compile(
    r"^(?:please\s+)?(?:search|google|look\s+up)\s+(?:for\s+)?(?P<query>.+)$", re.I
)
_SEARCH_INLINE = re.compile(
    r"^(?P<query>.+?)\s+(?:search|khojo|खोजो|ढूंढो)\s*(?:karo|kar\s*do|करो|कर\s*दो)?[.!?।]*$",
    re.I,
)
_CANCEL = re.compile(
    r"^(?:please\s+)?(?:cancel|stop|abort|never\s*mind|nevermind|रद्द|रोको|rok\s*do|rokо)\b",
    re.I,
)
_AMBIGUOUS_OBJECT = re.compile(
    _token(
        r"open|close|focus|launch|start|delete|remove|move|rename|trash|kholo|khol|"
        r"खोलो|खोल|बंद|हटाओ|मिटाओ|चालू"
    )
    + r"\s+"
    + _token(
        r"it|this|that|these|those|the\s+app|the\s+application|the\s+file|the\s+note|"
        r"the\s+folder|application|app|file|note|folder|उसे|इसे|यह|इसको|उसको|isko|usko"
    )
    + r"|"
    + _token(r"it|this|that|इसे|उसे|इसको|उसको|isko|usko|यह")
    + r"\s+"
    + _token(
        r"open|close|focus|launch|start|delete|remove|move|rename|kholo|khol|"
        r"खोलो|खोल|बंद|हटाओ|चालू"
    ),
    re.I,
)
_OR_CHOICE = re.compile(rf"\b(?:{_APP})\s+(?:or|ya|या)\s+(?:{_APP})\b", re.I)
_EXPLAIN_PREFIX = re.compile(
    r"^\s*(?:explain|describe|what\s+is|what\s+does|what\s+do|how\s+(?:do|does|can|to|would)|"
    r"why|tell\s+me\s+about|meaning\s+of|difference\s+between|samjhao|samjha|kya\s+hai|"
    r"क्या\s+है|समझाओ|समझाइए)(?![A-Za-z])",
    re.I,
)
# Educational phrasing can appear after the topic ("Binary search kya hai?").
_EXPLAIN_ANYWHERE = re.compile(
    _token(
        r"kya\s+(?:hai|hain|hota|hoti|hote)|samjhao|samjha|samjhaao|matlab|meaning|translate|"
        r"define|what\s+is|what\s+does|what\s+are|why\s+is|why\s+do|explain|describe|"
        r"क्या\s+है|समझाओ|समझाइए"
    ),
    re.I,
)
_HOW_TO_QUESTION = re.compile(
    _token(r"how\s+(?:do|does|can|to|would|should)|how\s+to|kaise|कैसे"), re.I
)
_EDUCATIONAL = re.compile(
    r"^\s*(?:(?:write|create|generate|give|show|make)\b[^\n]*\b"
    r"(?:example|code|snippet|program|script|sample)\b|translate|convert|define)\b",
    re.I,
)
_NOT_APP_AFTER = re.compile(rf"(?P<app>{_APP})\s+(?:nahi|nahin|नहीं|not|mat)(?![A-Za-z])", re.I)
_ONLY_APP = re.compile(rf"(?:only|just|sirf|सिर्फ)\s+(?P<app>{_APP})", re.I)
_WITHOUT_APP = re.compile(
    rf"(?:without\s+(?:opening\s+)?|bina\s+|बिना\s+)(?P<app>{_APP})"
    rf"(?:\s+(?:khole|kholo|khol|खोले|खोलो|खोल))?",
    re.I,
)
_NOT_APP = re.compile(rf"(?:not|except|nahi|नहीं)\s+(?P<app>{_APP})", re.I)
_STATE_RESTRICTION = re.compile(
    r"(?<![A-Za-z])(?:leave|keep|stay|remain|rehne|rehna|band\s+hi|closed|close\s+rakho|"
    r"open\s+na|without\s+opening|बंद\s+ही|रहने|मत\s+खोल)(?![A-Za-z])|बंद\s+रह",
    re.I,
)
_NEGATION = re.compile(
    _token(r"do\s+not|don't|dont|never|no|not|mat|na|nahi|nahin|मत|नहीं|मना"), re.I
)
_QUOTES = re.compile(r"\"[^\"]*\"|'[^']*'|“[^”]*”|‘[^’]*’")

_CLAUSE_SPLIT = re.compile(
    r"\s*(?:,\s*and\s+|,\s*|;\s*|\band\s+then\b|\bthen\b|\band\b|\baur\b|\bphir\b|"
    r"\bऔर\b|\bफिर\b|\bbut\b|\blekin\b|\bmagar\b|\bपर\b|\bलेकिन\b)\s*",
    re.I,
)

_ACTION_HINTS = re.compile(
    _token(
        r"open|close|launch|focus|lock|shutdown|shut\s+down|restart|reboot|create|delete|"
        r"remove|move|rename|write|read|list|find|search|set|change|volume|brightness|note|file|"
        r"folder|browser|tab|summarize|trash|play|start|"
        r"खोलो|खोल|बंद|बनाओ|हटाओ|पढ़ो|खोजो|बदलो|करो|चालू|"
        r"kholo|khol|band|banao|hatao|padho|khojo|badlo|karo|chalu"
    ),
    re.I,
)

_NEGATIVE_PREFIX = re.compile(r"(?:^|[\s(])(?:-|−|minus|negative|neg|माइनस|निगेटिव)\s*$", re.I)

_NUMBER_WORDS: dict[str, int] = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
    "hundred": 100,
    "ek": 1,
    "do": 2,
    "teen": 3,
    "bees": 20,
    "tees": 30,
    "chaalis": 40,
    "chalis": 40,
    "pachas": 50,
    "sattar": 70,
    "sau": 100,
    "एक": 1,
    "दो": 2,
    "तीन": 3,
    "बीस": 20,
    "तीस": 30,
    "चालीस": 40,
    "पचास": 50,
    "सत्तर": 70,
    "सौ": 100,
}

_CATEGORY_HINTS: dict[ToolCategory, re.compile] = {
    ToolCategory.APPLICATIONS: re.compile(
        _token(
            r"app|application|open|launch|close|focus|calculator|calc|notepad|brave|"
            r"kholo|khol|खोलो|खोल|बंद|कैलकुलेटर|नोटपैड|ब्रेव"
        ),
        re.I,
    ),
    ToolCategory.SYSTEM: re.compile(
        _token(
            r"system|battery|ram|memory|volume|brightness|ब्राइटनेस|lock|shutdown|shut\s+down|"
            r"restart|reboot|status|बैटरी|मेमोरी|आवाज़|सिस्टम|लॉक|शटडाउन|रीस्टार्ट"
        ),
        re.I,
    ),
    ToolCategory.BROWSER: re.compile(
        _token(
            r"browser|search|website|url|google|tab|summarize|summarise|web|page|"
            r"khojo|खोजो|सर्च|ब्राउज़र|वेबसाइट"
        ),
        re.I,
    ),
    ToolCategory.FILESYSTEM: re.compile(
        _token(
            r"file|files|folder|directory|path|rename|move|delete|trash|list|find|"
            r"document|documents|फ़ाइल|फाइल|फोल्डर"
        ),
        re.I,
    ),
    ToolCategory.NOTES: re.compile(_token(r"note|notes|नोट"), re.I),
}

# Ordinary questions/statements must not be routed as actions just because a word like
# "band" (close, or music group) appears. An imperative form wins.
_INFORMATIONAL = re.compile(_token(r"kaun\s*sa|kaunsa|kaun|kya|hai|कौन\s*सा|क्या|है"), re.I)
_IMPERATIVE = re.compile(
    _token(
        r"kholo|khol|band\s+karo|banao|hatao|padho|khojo|badlo|karo|kar\s*do|"
        r"खोलो|खोल|बंद\s+करो|बनाओ|हटाओ|पढ़ो|खोजो|बदलो|करो|चालू\s+करो"
    ),
    re.I,
)
# A question about a real tool topic ("what files are in docs") stays actionable.
_TOPIC_HINTS = re.compile(
    _token(
        r"note|notes|file|files|folder|directory|browser|app|application|calculator|notepad|"
        r"brave|system|battery|ram|memory|volume|brightness|lock|shutdown|restart|tab|url|"
        r"नोट|फ़ाइल|फाइल|फोल्डर|ब्राउज़र|सिस्टम|बैटरी|मेमोरी|रैम|आवाज़|ब्राइटनेस|लॉक"
    ),
    re.I,
)

# Note bodies are data: action words after a payload marker are not separate requests.
_NOTE_PAYLOAD = re.compile(
    r"(?:write|create|make|save|banao|बनाओ)\s+(?:a\s+)?note\b[^\n]{0,60}?"
    r"(?:saying|that\s+says|containing|content|about|जिसमें|likha)",
    re.I,
)

# Explicit ordering: "A before B", "A after B", "After B, A", "X ke baad Y".
# Rewritten into an ordered clause list; never applied inside quotes, payloads or searches.
_ORDER_MARKER = re.compile(
    r"(?<![A-Za-z])(?P<marker>before|after)(?![A-Za-z])"
    r"|(?P<hi>ke\s+baad|ke\s+pehle|se\s+pehle|के\s+बाद|के\s+पहले|से\s+पहले)",
    re.I,
)
_GERUNDS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?<![A-Za-z])opening(?![A-Za-z])", re.I), "open"),
    (re.compile(r"(?<![A-Za-z])reading(?![A-Za-z])", re.I), "read"),
    (re.compile(r"(?<![A-Za-z])kholne(?![A-Za-z])", re.I), "kholo"),
    (re.compile(r"(?<![A-Za-z])padhne(?![A-Za-z])", re.I), "padho"),
    (re.compile("खोलने"), "खोलो"),
    (re.compile("पढ़ने"), "पढ़ो"),
)
_BEFORE_MARKERS = frozenset({"before", "ke pehle", "se pehle", "के पहले", "से पहले"})


def _normalize_gerunds(text: str) -> str:
    for pattern, replacement in _GERUNDS:
        text = pattern.sub(replacement, text)
    return text


def _order_marker(text: str) -> re.Match[str] | None:
    spans = _quoted_spans(text)
    return next(
        (
            candidate
            for candidate in _ORDER_MARKER.finditer(text)
            if not _inside_quotes(candidate.start(), spans)
        ),
        None,
    )


def _ordering_rewrite(text: str) -> str | None:
    match = _order_marker(text)
    if match is None:
        return None
    marker = (match.group("marker") or match.group("hi") or "").lower()
    postposition = match.group("hi") is not None
    left = text[: match.start()].strip(" ,.;")
    right = text[match.end() :].strip(" ,.;")
    if not left and not right:
        return None
    if not left:
        parts = right.split(",", 1)
        anchor, other = parts[0], (parts[1] if len(parts) > 1 else "")
    elif not right:
        return None
    else:
        anchor, other = (left, right) if postposition else (right, left)
    anchor = _normalize_gerunds(anchor.strip())
    other = _normalize_gerunds(other.strip())
    if not anchor or not other:
        return None
    ordered = [other, anchor] if marker in _BEFORE_MARKERS else [anchor, other]
    return ", ".join(ordered)


_REPETITION = re.compile(
    _token(
        r"twice|two\s+times|again|do\s+baar|\u0926\u094b\s+\u092c\u093e\u0930|\u0926\u0941\u092c\u093e\u0930\u093e"
    ),
    re.I,
)

_LANGUAGE_MARKERS = re.compile(
    r"\b(?:karo|kholo|khol|kitni|kitna|hai|hain|bhai|yaar|nahi|nahin|mat|kar\s*do|"
    r"batao|samjhao|kya|meri|mera)\b",
    re.I,
)


@dataclass(frozen=True)
class _Match:
    commands: tuple[DetectedCommand, ...]
    restrictions: tuple[str, ...]
    matched: bool


def normalize(text: str) -> str:
    """Whitespace normalization that preserves Devanagari and punctuation."""
    return " ".join(text.replace("\u200d", "").replace("\u200c", "").split())


def detect_language(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    if _LANGUAGE_MARKERS.search(text):
        return "hinglish"
    return "en"


def mentioned_apps(text: str) -> list[str]:
    found: list[str] = []
    lowered = text.lower()
    for alias, app in APP_ALIASES.items():
        if re.search(rf"(?<![\w]){re.escape(alias)}(?![\w])", lowered) and app not in found:
            found.append(app)
    return found


def _parse_number(token: str) -> int | None:
    token = token.strip().lower()
    if token.isdigit():
        return int(token)
    return _NUMBER_WORDS.get(token)


def _quoted_spans(text: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in _QUOTES.finditer(text)]


def _inside_quotes(position: int, spans: list[tuple[int, int]]) -> bool:
    return any(start <= position < end for start, end in spans)


def _negated(clause: str, match_start: int) -> bool:
    prefix = clause[:match_start]
    return bool(_NEGATION.search(prefix))


def _command(
    tool: str, args: dict[str, object], source: str, problem: str | None = None
) -> DetectedCommand:
    if tool == "note.read" and isinstance(args.get("title"), str):
        args = {**args, "title": _clean_title(str(args["title"]))}
    return DetectedCommand(tool=tool, args=args, source_text=source[:200], problem=problem)


def _match_clause(clause: str, *, mixed: bool = False) -> _Match:
    text = clause.strip()
    if not text:
        return _Match((), (), False)
    spans = _quoted_spans(text)
    commands: list[DetectedCommand] = []
    restrictions: list[str] = []
    matched = False

    for pattern in (_OPEN_EN, _OPEN_INLINE, _OPEN_INLINE_HINDI, _OPEN_APP_START, _OPEN_PEHLE):
        for match in pattern.finditer(text):
            if _inside_quotes(match.start(), spans):
                continue
            matched = True
            app = APP_ALIASES[match.group("app").lower()]
            if _negated(text, match.start()):
                restrictions.append(f"do not open {app}")
            else:
                commands.append(_command("app.open", {"app_id": app}, match.group(0)))
            break

    url_match = _URL_OPEN.search(text) if mixed else None
    if url_match and not _inside_quotes(url_match.start(), spans):
        matched = True
        url = url_match.group("url").rstrip(".,;!?।)]")
        commands.append(_command("browser.open", {"url": url}, url_match.group(0)))

    note_match = _NOTE_READ.search(text) if mixed else None
    if note_match and not _inside_quotes(note_match.start(), spans):
        title = _FILLER.sub(
            "",
            note_match.group("title")
            or note_match.group("title2")
            or note_match.group("title3")
            or "",
        )
        title = _clean_title(title)
        if title.lower() in ("a", "an", "the"):
            title = ""
        if title:
            matched = True
            commands.append(_command("note.read", {"title": title}, note_match.group(0)))
        else:
            # A naming marker with no title is a question, never an empty-title operation.
            matched = True
            restrictions.append("missing note title")

    verb_first = _NOTE_READ_VERB_FIRST.search(text) if mixed else None
    if verb_first and not _inside_quotes(verb_first.start(), spans):
        title = _FILLER.sub("", verb_first.group("title")).strip().rstrip(".,;!?।")
        if title.lower() in ("a", "an", "the"):
            title = ""
        if title:
            matched = True
            commands.append(_command("note.read", {"title": title}, verb_first.group(0)))

    url_final = _URL_OPEN_FINAL.search(text) if mixed else None
    if url_final and not _inside_quotes(url_final.start(), spans):
        matched = True
        url = url_final.group("url").rstrip(".,;!?।)]")
        commands.append(_command("browser.open", {"url": url}, url_final.group(0)))

    title_first = _NOTE_READ_TITLE_FIRST.search(text) if mixed else None
    if title_first and not _inside_quotes(title_first.start(), spans):
        title = _FILLER.sub("", title_first.group("title")).strip().rstrip(".,;!?।")
        if title and title.lower() not in ("a", "an", "the"):
            matched = True
            commands.append(_command("note.read", {"title": title}, title_first.group(0)))

    file_final = _FILE_READ_FINAL.search(text) if mixed else None
    if file_final and not _inside_quotes(file_final.start(), spans):
        path = (file_final.group("path") or file_final.group("path2") or "").rstrip(".,;!?।")
        if path:
            matched = True
            commands.append(_command("file.read", {"path": path}, file_final.group(0)))

    list_match = _NOTE_LIST.search(text) if mixed else None
    if list_match and not _inside_quotes(list_match.start(), spans):
        matched = True
        commands.append(_command("note.list", {}, list_match.group(0)))

    file_match = _FILE_READ.search(text) if mixed else None
    if file_match and not _inside_quotes(file_match.start(), spans):
        path = (
            file_match.group("path") or file_match.group("path2") or file_match.group("path3") or ""
        )
        path = path.strip().rstrip(".,;!?।")
        if path:
            matched = True
            commands.append(_command("file.read", {"path": path}, file_match.group(0)))

    only_match = _ONLY_APP.search(text)
    if only_match and not commands:
        app = APP_ALIASES[only_match.group("app").lower()]
        commands.append(_command("app.open", {"app_id": app}, only_match.group(0)))
        matched = True

    for pattern in (_WITHOUT_APP, _NOT_APP, _NOT_APP_AFTER):
        for negative in pattern.finditer(text):
            app = APP_ALIASES[negative.group("app").lower()]
            restrictions.append(f"do not open {app}")
            matched = True

    for query_pattern, tool in (
        (_BATTERY_QUERY, "system.battery"),
        (_MEMORY_QUERY, "system.memory"),
    ):
        keyword = _BATTERY if tool == "system.battery" else _MEMORY
        keyword_match = keyword.search(text)
        if keyword_match and query_pattern.search(text) and _STATUS_CONTEXT.search(text):
            if _inside_quotes(keyword_match.start(), spans):
                continue
            matched = True
            if _negated(text, keyword_match.start()):
                restrictions.append(f"do not check {tool.split('.')[1]}")
            else:
                commands.append(_command(tool, {}, keyword_match.group(0)))
            break

    status_match = _STATUS.search(text)
    if status_match and not _inside_quotes(status_match.start(), spans):
        matched = True
        if _negated(text, status_match.start()):
            restrictions.append("do not check system status")
        else:
            commands.append(_command("system.status", {}, status_match.group(0)))

    for pattern, tool, label, maximum in (
        (_VOLUME_SET, "system.volume", "Volume", 100),
        (_BRIGHTNESS_SET, "system.brightness", "Brightness", 100),
    ):
        match = pattern.search(text)
        if match is None or _inside_quotes(match.start(), spans):
            continue
        matched = True
        raw = match.group("value1") or match.group("value2") or ""
        value = _parse_number(raw)
        # A leading minus/negative word is part of the number: "-10" is invalid, never 10.
        span_start = match.start("value1") if match.group("value1") else match.start("value2")
        if value is not None and _NEGATIVE_PREFIX.search(text[:span_start]):
            value = -value
        if _negated(text, match.start()):
            restrictions.append(f"do not change {label.lower()}")
            continue
        if value is None:
            continue
        if value < 0 or value > maximum:
            commands.append(
                _command(
                    tool,
                    {"value": value},
                    match.group(0),
                    problem=f"{label} must be between 0 and {maximum}.",
                )
            )
        else:
            commands.append(_command(tool, {"value": value}, match.group(0)))

    seen_settings = {command.tool for command in commands}
    for to_match in _SETTING_TO.finditer(text) if mixed else ():
        if _inside_quotes(to_match.start(), spans):
            continue
        name = to_match.group("name").lower()
        tool = "system.volume" if name in ("volume", "आवाज़") else "system.brightness"
        if tool in seen_settings:
            continue
        matched = True
        value = int(to_match.group("value"))
        label = "Volume" if tool == "system.volume" else "Brightness"
        if _negated(text, to_match.start()):
            restrictions.append(f"do not change {label.lower()}")
            continue
        if value > 100:
            commands.append(
                _command(
                    tool,
                    {"value": value},
                    to_match.group(0),
                    problem=f"{label} must be between 0 and 100.",
                )
            )
        else:
            commands.append(_command(tool, {"value": value}, to_match.group(0)))
        seen_settings.add(tool)

    for name, tool, label in (
        ("volume", "system.volume", "Volume"),
        ("brightness", "system.brightness", "Brightness"),
    ):
        negated_value = re.search(
            rf"(?:{name}|{'आवाज़' if name == 'volume' else 'ब्राइटनेस'})[^\n]{{0,12}}?"
            rf"(?:minus|negative|neg|माइनस|निगेटिव|-|−)\s*(\d{{1,6}})",
            text,
            re.I,
        )
        if negated_value and not any(command.tool == tool for command in commands):
            matched = True
            commands.append(
                _command(
                    tool,
                    {"value": -int(negated_value.group(1))},
                    negated_value.group(0),
                    problem=f"{label} must be between 0 and 100.",
                )
            )

    search = _SEARCH_EN.match(text) or _SEARCH_INLINE.match(text)
    if search is not None and not _inside_quotes(search.start(), spans):
        query = search.group("query").strip(" ?.!")
        if query and not _EXPLAIN_PREFIX.match(query):
            matched = True
            if _negated(text, search.start()):
                restrictions.append(f"do not search for {query}")
            else:
                commands.append(_command("browser.search", {"query": query}, search.group(0)))

    # "Leave Notepad closed" is a restriction, never an open or close request.
    if not commands and _STATE_RESTRICTION.search(text):
        for app in mentioned_apps(text):
            restrictions.append(f"do not open {app}")
        matched = True

    # A negated clause that names no registered target is still an explicit restriction.
    if not commands and not restrictions and _NEGATION.search(text) and _ACTION_HINTS.search(text):
        restrictions.append(text[:200])
        matched = True

    # A search request's text is a query, not an app-open instruction:
    # "Search for how to open Brave and Calculator."
    if any(command.tool == "browser.search" for command in commands):
        commands = [command for command in commands if command.tool != "app.open"]

    return _Match(tuple(commands), tuple(restrictions), matched)


def _split_clauses(text: str) -> list[str]:
    """Split action clauses without splitting inside quoted content."""
    spans = _quoted_spans(text)
    if not spans:
        return [clause for clause in _CLAUSE_SPLIT.split(text) if clause.strip()]
    saved: list[str] = []
    parts: list[str] = []
    last = 0
    for index, (start, end) in enumerate(spans):
        saved.append(text[start:end])
        parts.append(text[last:start])
        parts.append(f" \u0000{index}\u0000 ")
        last = end
    parts.append(text[last:])
    clauses = [clause for clause in _CLAUSE_SPLIT.split("".join(parts)) if clause.strip()]
    restored: list[str] = []
    for clause in clauses:
        for index, span in enumerate(saved):
            clause = clause.replace(f"\u0000{index}\u0000", span)
        restored.append(clause)
    return restored


def _propagate_shared_open(matches: list[_Match], clauses: list[str]) -> list[_Match]:
    """A shared application-open verb is copied to adjacent verb-less clauses.

    "Open Brave and Calculator." (verb first) and "ब्रेव और नोटपैड खोलो।" (verb last)
    both become two ordered app.open commands. Only application opening is propagated;
    searches, notes and any negated or already matched clause are left untouched.
    """
    result = list(matches)

    def can_fill(index: int) -> list[str] | None:
        current = matches[index]
        if current.matched or current.commands or current.restrictions:
            return None
        clause = clauses[index]
        if _NEGATION.search(clause) or _QUOTES.search(clause):
            return None
        if _STATE_RESTRICTION.search(clause):
            return None
        if _ACTION_HINTS.search(clause):
            return None  # a verb-less clause only; "focus Calculator" must not become open
        apps = mentioned_apps(clause)
        return apps if len(apps) == 1 else None

    for index in range(1, len(result)):
        apps = can_fill(index)
        if apps is None:
            continue
        if any(command.tool == "app.open" for command in result[index - 1].commands):
            result[index] = _Match(
                (_command("app.open", {"app_id": apps[0]}, clauses[index]),), (), True
            )
    for index in range(len(result) - 2, -1, -1):
        apps = can_fill(index)
        if apps is None:
            continue
        if any(command.tool == "app.open" for command in result[index + 1].commands):
            result[index] = _Match(
                (_command("app.open", {"app_id": apps[0]}, clauses[index]),), (), True
            )
    return result


def _dedupe(commands: list[DetectedCommand]) -> list[DetectedCommand]:
    seen: set[tuple[str, str]] = set()
    result: list[DetectedCommand] = []
    for command in commands:
        key = (command.tool, repr(sorted(command.args.items())))
        if key in seen:
            continue
        seen.add(key)
        result.append(command)
    return result


def select_tool_categories(text: str) -> list[ToolCategory]:
    """Conservative keyword-based catalog selection (never all tools by default)."""
    selected = [category for category, pattern in _CATEGORY_HINTS.items() if pattern.search(text)]
    if re.search(
        r"(?:[A-Za-z0-9._-]+/[A-Za-z0-9._/-]+|\.(?:txt|md|csv|json|log|py)\b)", text, re.I
    ):
        if ToolCategory.FILESYSTEM not in selected:
            selected.append(ToolCategory.FILESYSTEM)
    if re.search(r"https?://\S+|www\.\S+", text, re.I):
        if ToolCategory.BROWSER not in selected:
            selected.append(ToolCategory.BROWSER)
    if not selected:
        # Action-like but unrecognised: offer the everyday categories only.
        return [ToolCategory.APPLICATIONS, ToolCategory.SYSTEM, ToolCategory.BROWSER]
    return selected


def _is_status_query(text: str) -> bool:
    return bool(
        (_BATTERY.search(text) and _BATTERY_QUERY.search(text) and _STATUS_CONTEXT.search(text))
        or (_MEMORY.search(text) and _MEMORY_QUERY.search(text) and _STATUS_CONTEXT.search(text))
        or _STATUS.search(text)
    )


# ---------------------------------------------------------------------------
# Batch 8G: operation-aware missing-target / ambiguous-reference detection.
# General grammar only: never case IDs or benchmark sentences. A generic request
# must clarify instead of inventing a note title, file path, value or app.
# ---------------------------------------------------------------------------

_MT_NOTE_NOUN = r"notes?|नोट"
_MT_FILE_NOUN = r"files?|फ़ाइल|फाइल"
_MT_NOTE_VERB = r"read|open|padho|padh|पढ़ो|पढ़|खोलो|खोल"
_MT_FILE_VERB = r"open|read|kholo|khol|खोलो|खोल|पढ़ो|पढ़"
_MT_GENERIC_SELECTION = (
    r"one\s+of\s+(?:my|the)|any|some|\bone\b|\ba\b|\ban\b|\bek\b|\bkoi\b|"
    r"कोई|एक|में\s+से"
)
_MT_TITLE_MARKER = r"titled?|named?|\btitle\b|शीर्षक|नाम"
_MT_PATH_SHAPE = (
    r"[A-Za-z0-9._-]+/[A-Za-z0-9._/-]+|[A-Za-z0-9._-]+\."
    r"(?:txt|md|csv|json|log|py|pdf|docx?|xlsx?)\b"
)
_MT_CONTENT_MARKER = (
    r"\bsaying\b|that\s+says|containing|content|\babout\b|"
    r"jis\s*me(?:in|n)?|jisme(?:in|n)?|जिसमें|जिसमे"
)
_MT_CREATE_VERB = r"write|create|make|save|likho|likha|banao|बनाओ|लिखो|लिख"
_MT_CHANGE_VERB = r"adjust|change|set|turn|increase|decrease|badlo|बदलो|करो|कम|ज़्यादा|ज्यादा"
_MT_STATUS_WORDS = r"\bwhat\b|\bcurrent\b|\bnow\b|kitna|kitni|कितना|कितनी|कितने"


_MT_TITLE_STOP = frozenset(
    {
        "a",
        "an",
        "the",
        "one",
        "ek",
        "koi",
        "my",
        "mine",
        "mera",
        "meri",
        "mere",
        "this",
        "that",
        "these",
        "those",
        "of",
        "to",
        "and",
        "or",
        "aur",
        "या",
        "और",
        "एक",
        "कोई",
        "मेरा",
        "मेरी",
        "मेरे",
        "में",
        "से",
        "को",
        "है",
        "हैं",
    }
)
_MT_TITLE_VERB = frozenset(
    {
        "read",
        "open",
        "padho",
        "padh",
        "kholo",
        "khol",
        "list",
        "show",
        "dikhao",
        "पढ़ो",
        "पढ़",
        "खोलो",
        "खोल",
        "दिखाओ",
        "लिस्ट",
    }
)


def _mt_note_has_adjacent_title(text: str) -> bool:
    """A content word directly next to a note noun is a concrete title.

    Quantifiers, connectors and read/open verbs are not titles, so cross-clause
    text (``Calculator kholo aur ek note padho``) does not name a note.
    """
    words = re.findall(rf"[{_WORD_CHARS}]+", text.lower())
    for index, word in enumerate(words):
        if word not in ("note", "notes", "नोट"):
            continue
        for neighbor in (index - 1, index + 1):
            if not (0 <= neighbor < len(words)):
                continue
            token = words[neighbor]
            if token in _MT_TITLE_STOP or token in _MT_TITLE_VERB:
                continue
            if re.fullmatch(r"\d+", token):
                continue
            return True
    return False


def _mt_has_number(text: str) -> bool:
    if re.search(r"\d", text):
        return True
    words = sorted(_NUMBER_WORDS, key=len, reverse=True)
    return (
        re.search(r"\b(?:" + "|".join(re.escape(w) for w in words) + r")\b", text, re.I) is not None
    )


def missing_required_target(text: str) -> str | None:
    """Return a clarification question when a known operation lacks a target/value.

    Returns ``None`` when the request is complete, is not an operation that needs
    a target, or already names a concrete target. This never invents a resource.
    """
    t = normalize(text)
    lang = detect_language(t)
    # note/file wording matches semantic_validator._TARGET_QUESTIONS exactly so the
    # same clarification has one canonical message regardless of which layer raises it.
    questions = {
        "note": {
            "en": "Which note would you like me to read?",
            "hi": "आप कौन सा नोट पढ़ना चाहते हैं?",
            "hinglish": "Kaunsa note padhna hai?",
        },
        "file": {
            "en": "Which file would you like me to use?",
            "hi": "आप कौन सी फ़ाइल इस्तेमाल करना चाहते हैं?",
            "hinglish": "Kaunsi file use karni hai?",
        },
        "volume": {
            "en": "What volume level should I set? Please give a number from 0 to 100.",
            "hi": "वॉल्यूम कितना रखना है? कृपया 0 से 100 के बीच एक संख्या बताएं।",
            "hinglish": "Volume kitna set karna hai? 0 se 100 ke beech number batao.",
        },
        "brightness": {
            "en": "What brightness level should I set? Please give a number from 0 to 100.",
            "hi": "ब्राइटनेस कितनी रखनी है? कृपया 0 से 100 के बीच एक संख्या बताएं।",
            "hinglish": "Brightness kitni set karni hai? 0 se 100 ke beech number batao.",
        },
        "note_title": {
            "en": "What title should the new note have? Please name it; the content is saved.",
            "hi": "नए नोट का शीर्षक क्या होगा? कृपया नाम बताएं; सामग्री सुरक्षित है।",
            "hinglish": "Naye note ka title kya hoga? Naam batao; content saved hai.",
        },
    }

    quoted = bool(_QUOTES.search(t))
    is_create_content = bool(
        re.search(_MT_CREATE_VERB, t, re.I)
        and re.search(_MT_NOTE_NOUN, t, re.I)
        and re.search(_MT_CONTENT_MARKER, t, re.I)
    )

    # 1) Read/open a note generically ("one of my notes", "ek note padho", bare "नोट पढ़ो").
    #    A note-create payload ("write a note saying/open ...") is content, not a read.
    if (
        not is_create_content
        and re.search(_MT_NOTE_NOUN, t, re.I)
        and re.search(_MT_NOTE_VERB, t, re.I)
    ):
        explicit_title = (
            _mt_note_has_adjacent_title(t)
            or re.search(_MT_TITLE_MARKER, t, re.I) is not None
            or quoted
        )
        generic = re.search(_MT_GENERIC_SELECTION, t, re.I) is not None or re.search(
            r"(?:the|my)\s+note\b|नोट\s*(?:पढ़ो|पढ़|खोलो)", t, re.I
        )
        if not explicit_title and generic:
            return questions["note"][lang]

    # 2) Open/read a file generically ("one of my files", "ek file kholo").
    if re.search(_MT_FILE_NOUN, t, re.I) and re.search(_MT_FILE_VERB, t, re.I):
        has_path = re.search(_MT_PATH_SHAPE, t, re.I) is not None
        explicit = has_path or re.search(_MT_TITLE_MARKER, t, re.I) is not None or quoted
        generic = re.search(_MT_GENERIC_SELECTION, t, re.I) is not None or re.search(
            r"(?:the|my)\s+file\b|फ़ाइल\s*(?:खोलो|पढ़ो)|फाइल\s*(?:खोलो|पढ़ो)", t, re.I
        )
        if not explicit and generic:
            return questions["file"][lang]

    # 3) Change volume/brightness without a level.
    for noun, key in (
        (r"volume|sound|वॉल्यूम|आवाज़|आवाज", "volume"),
        (r"brightness|ब्राइटनेस", "brightness"),
    ):
        if re.search(noun, t, re.I) and re.search(_MT_CHANGE_VERB, t, re.I):
            if re.search(r"mute|unmute|म्यूट", t, re.I):
                continue
            # A negated change ("do not change volume", "volume mat badlo") is a
            # restriction, not a missing-value action.
            if _NEGATION.search(t):
                continue
            if re.search(_MT_STATUS_WORDS, t, re.I):
                continue
            if not _mt_has_number(t):
                return questions[key][lang]

    # 4) Create a note from content but without a title ("note saying/containing ...").
    if is_create_content:
        marker = re.search(_MT_CONTENT_MARKER, t, re.I)
        assert marker is not None
        prefix = t[: marker.start()]
        title_before = (
            re.search(_MT_TITLE_MARKER, prefix, re.I) is not None
            or _QUOTES.search(prefix) is not None
        )
        if not title_before:
            return questions["note_title"][lang]

    return None


def note_content_needs_title(text: str) -> bool:
    """True for an untitled note whose body is introduced by a content marker.

    The body is data: command-like words inside it must never authorize a system
    operation. This predicate lets the planner clarify the missing title even when
    the model wrongly promoted an embedded command to a consequential step.
    """
    t = normalize(text)
    if not (
        re.search(_MT_CREATE_VERB, t, re.I)
        and re.search(_MT_NOTE_NOUN, t, re.I)
        and re.search(_MT_CONTENT_MARKER, t, re.I)
    ):
        return False
    marker = re.search(_MT_CONTENT_MARKER, t, re.I)
    assert marker is not None
    prefix = t[: marker.start()]
    return not (
        re.search(_MT_TITLE_MARKER, prefix, re.I) is not None or _QUOTES.search(prefix) is not None
    )


def analyze(text: str) -> IntentResult:
    """Classify one user message without any model call."""
    normalized = normalize(text)
    if not normalized:
        raise ValueError("Empty request.")
    if len(normalized) > MAX_INPUT_LENGTH:
        raise ValueError("Request is too long.")
    base = {
        "normalized_text": normalized,
        "tool_categories": select_tool_categories(normalized),
    }

    if _CANCEL.match(normalized):
        return IntentResult(category=IntentCategory.CANCEL, reason="Explicit cancel/stop.", **base)

    if _HOW_TO_QUESTION.search(normalized):
        return IntentResult(category=IntentCategory.CHAT, reason="Explanation/question.", **base)
    if _EXPLAIN_PREFIX.match(normalized) and not _is_status_query(normalized):
        return IntentResult(category=IntentCategory.CHAT, reason="Explanation/question.", **base)
    if _EXPLAIN_ANYWHERE.search(normalized) and not _is_status_query(normalized):
        return IntentResult(category=IntentCategory.CHAT, reason="Explanation/question.", **base)
    if _EDUCATIONAL.match(normalized):
        return IntentResult(
            category=IntentCategory.CHAT, reason="Educational/translation request.", **base
        )

    ambiguous = _AMBIGUOUS_OBJECT.search(normalized)
    if ambiguous and not (
        re.search(r"[A-Za-z0-9._-]+/[A-Za-z0-9._/-]+", normalized)
        and re.search(r"\b(?:file|folder|note)\b", ambiguous.group(0), re.I)
    ):
        return IntentResult(
            category=IntentCategory.CLARIFICATION,
            ambiguity=(
                "Which app or item do you mean? Please name it (for example Calculator or Notepad)."
            ),
            **base,
        )
    if _OR_CHOICE.search(normalized):
        return IntentResult(
            category=IntentCategory.CLARIFICATION,
            ambiguity="Please choose one app; I can only handle one target at a time.",
            **base,
        )

    payload = _NOTE_PAYLOAD.search(normalized) or _NOTE_PAYLOAD_2.search(normalized)
    matching_text = normalized[: payload.end()] if payload else normalized
    if not (_SEARCH_EN.match(matching_text) or _SEARCH_INLINE.match(matching_text)):
        rewritten = _ordering_rewrite(matching_text)
        if rewritten is not None:
            ordered_clauses = _split_clauses(rewritten)
            ordered_matches = [_match_clause(clause, mixed=True) for clause in ordered_clauses]
            if all(
                match.matched for match in _propagate_shared_open(ordered_matches, ordered_clauses)
            ):
                matching_text = rewritten
            else:
                rewritten = None
        if rewritten is None and _order_marker(matching_text) is not None:
            # An ordering word was found but the two sides could not be ordered safely.
            return IntentResult(
                category=IntentCategory.CLARIFICATION,
                ambiguity=(
                    "I could not tell which action should run first. "
                    "Please state the order or split the request."
                ),
                **base,
            )
    clauses = _split_clauses(matching_text)
    commands: list[DetectedCommand] = []
    restrictions: list[str] = []
    if len(clauses) > 1:
        matches = [_match_clause(clause, mixed=True) for clause in clauses]
        matches = _propagate_shared_open(matches, clauses)
        if all(m.matched for m in matches):
            for match in matches:
                commands.extend(match.commands)
                restrictions.extend(match.restrictions)
        elif any(m.matched for m in matches):
            # Only accept a whole-message fast path (e.g. a search query containing "and").
            # Partial matches must not silently drop the remaining clause.
            single = _match_clause(matching_text)
            if (
                single.commands
                and not single.restrictions
                and all(c.source_text.strip() == matching_text for c in single.commands)
            ):
                commands = list(single.commands)
                restrictions = list(single.restrictions)
    if not commands and not restrictions and len(clauses) <= 1:
        single = _match_clause(matching_text)
        commands = list(single.commands)
        restrictions = list(single.restrictions)

    deduped = _dedupe(commands)
    if len(deduped) > 5:
        return IntentResult(
            category=IntentCategory.CLARIFICATION,
            restrictions=restrictions[:10],
            ambiguity="I can handle at most 5 actions at once; please split the request.",
            **base,
        )
    commands = deduped[:5]
    restrictions = restrictions[:10]

    if "missing note title" in restrictions:
        language = detect_language(normalized)
        ambiguity = {
            "en": "Which note would you like me to read?",
            "hi": "आप कौन सा नोट पढ़ना चाहते हैं?",
            "hinglish": "Kaunsa note padhna hai?",
        }[language]
        return IntentResult(category=IntentCategory.CLARIFICATION, ambiguity=ambiguity, **base)

    if _REPETITION.search(_QUOTES.sub(" ", matching_text)):
        # Recognition-only probe: never execute its commands, never change routing.
        probe = [
            command
            for clause in _split_clauses(matching_text)
            for command in _match_clause(_REPETITION.sub(" ", clause), mixed=True).commands
        ]
        if probe and not all(command.tool == "browser.search" for command in probe):
            return IntentResult(
                category=IntentCategory.CLARIFICATION,
                ambiguity=(
                    "I can perform each action only once per request. "
                    "Please repeat the request or split it into separate steps."
                ),
                **base,
            )

    if commands:
        category = IntentCategory.MULTI_ACTION if len(commands) > 1 else IntentCategory.ACTION
        return IntentResult(
            category=category,
            commands=commands,
            restrictions=restrictions,
            **base,
        )
    if restrictions:
        return IntentResult(
            category=IntentCategory.CHAT,
            restrictions=restrictions,
            reason="Only negated instructions; no action requested.",
            **base,
        )
    if (
        _INFORMATIONAL.search(normalized)
        and not _IMPERATIVE.search(normalized)
        and not _TOPIC_HINTS.search(normalized)
    ):
        return IntentResult(
            category=IntentCategory.CHAT,
            reason="Informational question or statement; no imperative action.",
            **base,
        )
    if _ACTION_HINTS.search(_QUOTES.sub(" ", normalized)):
        return IntentResult(
            category=IntentCategory.ACTION,
            reason="Action-like request; needs planning.",
            **base,
        )
    return IntentResult(category=IntentCategory.CHAT, **base)
