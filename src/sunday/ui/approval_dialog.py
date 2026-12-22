"""Trusted approval dialog. Deny is the default; closing or Enter never approves."""

from __future__ import annotations

import contextlib
import time
from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from sunday.core.schemas import ApprovalOutcome, ApprovalRequest
from sunday.ui import theme


class ApprovalDialog(ctk.CTkToplevel):
    def __init__(
        self,
        parent: Any,
        request: ApprovalRequest,
        on_decision: Callable[[str, ApprovalOutcome], None],
        family: str = "Segoe UI",
    ) -> None:
        super().__init__(parent)
        self.request = request
        self.on_decision = on_decision
        self.decided = False
        self._grab_job: str | None = None
        self.title("Approval required (simulation)")
        self.geometry("660x430")
        self.minsize(560, 380)
        self.configure(fg_color=theme.BG)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self._deny)
        self.bind("<Escape>", lambda _event: self._deny())
        # Enter must never silently approve.
        self.bind("<Return>", lambda _event: self._deny_and_break())
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text="Approve this simulated action?",
            font=(family, 20, "bold"),
            text_color=theme.WARNING,
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 4))
        self.simulation_label = ctk.CTkLabel(
            self,
            text="SIMULATION ONLY · No real application, file or setting will change.",
            font=(family, 12, "bold"),
            text_color=theme.CYAN,
        )
        self.simulation_label.grid(row=1, column=0, sticky="w", padx=18, pady=(0, 10))

        details = ctk.CTkFrame(self, fg_color=theme.PANEL, corner_radius=8)
        details.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 10))
        details.grid_columnconfigure(1, weight=1)
        self.action_label = self._row(details, 0, "Action", request.summary, family)
        self.target_label = self._row(details, 1, "Target", request.target or "-", family)
        self.consequence_label = self._row(details, 2, "Consequence", request.consequence, family)
        self.reason_label = self._row(details, 3, "Permission reason", request.reason, family)
        remaining = max(0, int(request.expires_at_monotonic - time.monotonic()))
        self.expiry_label = self._row(
            details, 4, "Expires", f"automatically in ~{remaining} seconds (single use)", family
        )

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.grid(row=3, column=0, sticky="e", padx=18, pady=(0, 16))
        self.approve_button = ctk.CTkButton(
            buttons,
            text="Approve Once",
            command=self._approve,
            width=140,
            height=36,
            fg_color=theme.WARNING,
            hover_color="#D97706",
            text_color="#06121F",
            font=(family, 13, "bold"),
        )
        self.approve_button.grid(row=0, column=0, padx=(0, 10))
        self.deny_button = ctk.CTkButton(
            buttons,
            text="Deny",
            command=self._deny,
            width=120,
            height=36,
            fg_color=theme.PANEL,
            hover_color=theme.BORDER,
            border_width=2,
            border_color=theme.BORDER,
            text_color=theme.TEXT,
            font=(family, 13, "bold"),
        )
        self.deny_button.grid(row=0, column=1)
        # Safe default: focus (and therefore Space) lands on Deny.
        self.deny_button.focus_set()
        self._grab_job = self.after(50, self._grab)

    def _row(self, parent: Any, row: int, name: str, value: str, family: str) -> ctk.CTkLabel:
        ctk.CTkLabel(
            parent,
            text=f"{name}:",
            font=(family, 12, "bold"),
            text_color=theme.MUTED,
            anchor="nw",
        ).grid(row=row, column=0, sticky="nw", padx=(12, 8), pady=4)
        label = ctk.CTkLabel(
            parent,
            text=value,
            font=(family, 12),
            text_color=theme.TEXT,
            anchor="w",
            justify="left",
            wraplength=470,
        )
        label.grid(row=row, column=1, sticky="ew", padx=(0, 12), pady=4)
        return label

    def _grab(self) -> None:
        with contextlib.suppress(Exception):  # window may not be viewable yet
            self.grab_set()

    def _decide(self, outcome: ApprovalOutcome) -> None:
        if self.decided:
            return
        self.decided = True
        if self._grab_job is not None:
            with contextlib.suppress(Exception):  # the window may already be gone
                self.after_cancel(self._grab_job)
            self._grab_job = None
        with contextlib.suppress(Exception):  # no grab is fine
            self.grab_release()
        self.on_decision(self.request.approval_id, outcome)
        self.destroy()

    def _approve(self) -> None:
        self._decide(ApprovalOutcome.APPROVED)

    def _deny(self) -> None:
        self._decide(ApprovalOutcome.DENIED)

    def _deny_and_break(self) -> str:
        self._deny()
        return "break"
