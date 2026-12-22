"""Bounded, redacted activity panel for Agent Preview mode."""

from __future__ import annotations

import time
from typing import Any

import customtkinter as ctk

from sunday.core.schemas import ActivityRecord
from sunday.ui import theme

MAX_VISIBLE_LINES = 60


class ActivityPanel(ctk.CTkFrame):
    def __init__(self, parent: Any, family: str) -> None:
        super().__init__(
            parent,
            fg_color=theme.PANEL,
            corner_radius=8,
            border_width=1,
            border_color=theme.BORDER,
        )
        self.grid_columnconfigure(0, weight=1)
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=8, pady=(6, 0))
        ctk.CTkLabel(
            header,
            text="Activity (redacted, in-memory)",
            font=(family, 12, "bold"),
            text_color=theme.MUTED,
        ).pack(side="left")
        self.text = ctk.CTkTextbox(
            self,
            height=84,
            font=(family, 11),
            wrap="none",
            fg_color=theme.PANEL_ALT,
            text_color=theme.TEXT,
            border_width=0,
            corner_radius=6,
        )
        self.text.grid(row=1, column=0, sticky="ew", padx=8, pady=(2, 8))
        self.text.configure(state="disabled")

    def add(self, record: ActivityRecord) -> None:
        stamp = time.strftime("%H:%M:%S", time.localtime(record.timestamp))
        line = (
            f"{stamp}  {record.task_id[-8:]}  {record.capability}  "
            f"[{record.permission or '-'}]  {record.status}\n"
        )
        self.text.configure(state="normal")
        self.text.insert("end", line)
        lines = int(self.text.index("end-1c").split(".")[0])
        if lines > MAX_VISIBLE_LINES:
            self.text.delete("1.0", f"{lines - MAX_VISIBLE_LINES + 1}.0")
        self.text.configure(state="disabled")
        self.text.see("end")

    def clear(self) -> None:
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")
