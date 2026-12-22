"""Isolated in-memory simulation environment for agent tools.

Nothing here touches real applications, the real browser, real files, real
notes or real power state. Every observation is synthetic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

APP_IDS: tuple[str, ...] = ("calculator", "notepad", "brave")
MAX_VIRTUAL_PATH = 120

_PATH_SEGMENT = re.compile(r"^[A-Za-z0-9._ -]+$")


@dataclass
class AppInfo:
    app_id: str
    title: str
    unsaved_work: bool = False


@dataclass
class BrowserTab:
    tab_id: str
    url: str
    title: str
    content: str


@dataclass
class VirtualFile:
    path: str
    content: str


@dataclass
class Note:
    title: str
    content: str


@dataclass
class SimulationState:
    """All synthetic state used by simulated tools (never real system state)."""

    running_apps: dict[str, AppInfo] = field(default_factory=dict)
    active_app: str | None = None
    battery_percent: int = 62
    ram_used_percent: int = 48
    volume: int = 50
    brightness: int = 70
    tabs: dict[str, BrowserTab] = field(default_factory=dict)
    files: dict[str, VirtualFile] = field(default_factory=dict)
    notes: dict[str, Note] = field(default_factory=dict)
    trashed: dict[str, VirtualFile] = field(default_factory=dict)
    power_request: str | None = None
    locked: bool = False
    tab_counter: int = 0

    def __post_init__(self) -> None:
        if not self.files:
            self.files = {
                "docs/readme.txt": VirtualFile("docs/readme.txt", "SUNDAY simulation workspace."),
                "docs/notes.md": VirtualFile(
                    "docs/notes.md", "Agent notes live in the virtual notes store."
                ),
                "data/report.csv": VirtualFile("data/report.csv", "item,value\nsimulated,1\n"),
            }
        if not self.notes:
            self.notes = {
                "shopping": Note("shopping", "milk, eggs, chai"),
                "ideas": Note("ideas", "Try a deterministic fast path for battery status."),
            }

    def reset(self) -> None:
        """Explicitly reset the simulation (never resumes unfinished real work)."""
        self.running_apps.clear()
        self.tabs.clear()
        self.trashed.clear()
        self.active_app = None
        self.battery_percent = 62
        self.ram_used_percent = 48
        self.volume = 50
        self.brightness = 70
        self.power_request = None
        self.locked = False
        self.tab_counter = 0
        self.files = {
            "docs/readme.txt": VirtualFile("docs/readme.txt", "SUNDAY simulation workspace."),
            "docs/notes.md": VirtualFile(
                "docs/notes.md", "Agent notes live in the virtual notes store."
            ),
            "data/report.csv": VirtualFile("data/report.csv", "item,value\nsimulated,1\n"),
        }
        self.notes = {
            "shopping": Note("shopping", "milk, eggs, chai"),
            "ideas": Note("ideas", "Try a deterministic fast path for battery status."),
        }

    def next_tab_id(self) -> str:
        self.tab_counter += 1
        return f"tab{self.tab_counter}"

    def snapshot(self) -> dict[str, Any]:
        return {
            "running_apps": sorted(self.running_apps),
            "active_app": self.active_app,
            "battery_percent": self.battery_percent,
            "ram_used_percent": self.ram_used_percent,
            "volume": self.volume,
            "brightness": self.brightness,
            "tabs": sorted(self.tabs),
            "files": sorted(self.files),
            "notes": sorted(self.notes),
            "power_request": self.power_request,
            "locked": self.locked,
        }


def normalize_virtual_path(raw: str) -> str:
    """Validate a synthetic relative path; reject traversal and absolute paths."""
    path = raw.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    if not path or len(path) > MAX_VIRTUAL_PATH:
        raise ValueError("Path must be 1-120 characters.")
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        raise ValueError("Absolute paths are not allowed in the simulation.")
    parts = path.split("/")
    for part in parts:
        if part in ("", ".", ".."):
            raise ValueError("Path must not contain empty, '.' or '..' segments.")
        if not _PATH_SEGMENT.match(part):
            raise ValueError(f"Unsupported characters in path segment: {part!r}.")
    return "/".join(parts)


_PRIVATE_HOST = re.compile(
    r"(?:^localhost$|\.local$|\.localhost$|^127\.|^10\.|^192\.168\.|^169\.254\.|^0\.0\.0\.0$)",
    re.I,
)
_PRIVATE_172 = re.compile(r"^172\.(?:1[6-9]|2\d|3[01])\.")


def validate_public_http_url(raw: str) -> str:
    """Only http(s) public URLs; no credentials, no loopback/private hosts."""
    import ipaddress
    from urllib.parse import urlsplit

    value = raw.strip()
    if not value or len(value) > 300:
        raise ValueError("URL must be 1-300 characters.")
    parts = urlsplit(value)
    if parts.scheme.lower() not in ("http", "https"):
        raise ValueError("Only http/https URLs are allowed.")
    if parts.username is not None or parts.password is not None:
        raise ValueError("URLs with credentials are not allowed.")
    host = (parts.hostname or "").lower()
    if not host:
        raise ValueError("URL must include a host.")
    if host == "::1" or _PRIVATE_HOST.search(host) or _PRIVATE_172.match(host):
        raise ValueError("Loopback and private hosts are not allowed.")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return value  # A normal public hostname.
    if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
        raise ValueError("Loopback and private hosts are not allowed.")
    return value
