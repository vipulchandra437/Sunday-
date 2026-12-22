"""Dark navy + cyan theme and Windows font fallback."""

from __future__ import annotations

from tkinter import font as tkfont

BG = "#0B1220"
PANEL = "#111A2E"
PANEL_ALT = "#16213A"
BORDER = "#24324D"
TEXT = "#E2E8F0"
MUTED = "#94A3B8"
CYAN = "#22D3EE"
CYAN_DARK = "#0E7490"
SUCCESS = "#34D399"
WARNING = "#FBBF24"
ERROR = "#F87171"

FONT_CANDIDATES = ("Nirmala UI", "Segoe UI", "Arial")
MONO_CANDIDATES = ("Cascadia Mono", "Consolas", "Courier New")


def pick_font(candidates: tuple[str, ...] = FONT_CANDIDATES) -> str:
    try:
        available = set(tkfont.families())
    except Exception:  # noqa: BLE001 - no Tk root yet; fall back to first candidate
        return candidates[0]
    for name in candidates:
        if name in available:
            return name
    return candidates[-1]
