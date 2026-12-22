"""Minimal CustomTkinter desktop chat UI (Phase 1: text chat only)."""

from __future__ import annotations

import queue
import threading
from typing import Any

import customtkinter as ctk

from sunday.brain.providers.base import ProviderState, ProviderStatus
from sunday.brain.session import ChatSession, SessionEvent, create_provider
from sunday.core.config import Settings
from sunday.core.errors import (
    ApprovalError,
    ContextBudgetError,
    EmptyMessageError,
    SessionBusyError,
    TaskBusyError,
)
from sunday.core.schemas import (
    ActivityRecord,
    ApprovalOutcome,
    ApprovalRequest,
    TaskState,
)
from sunday.core.task_manager import AgentTaskManager
from sunday.ui import theme
from sunday.ui.activity_panel import ActivityPanel
from sunday.ui.approval_dialog import ApprovalDialog
from sunday.ui.task_card import task_header

PUMP_INTERVAL_MS = 50
MAX_TRANSCRIPT_CHARS = 120_000

STATUS_LABELS: dict[str, tuple[str, str]] = {
    "checking": ("Checking…", theme.MUTED),
    "generating": ("Generating…", theme.CYAN),
    "stopping": ("Cancelling…", theme.WARNING),
    "cancelled": ("Cancelled", theme.WARNING),
    "ready": ("Ready", theme.SUCCESS),
    "error": ("Error", theme.ERROR),
    "partial": ("Partially completed", theme.WARNING),
    "blocked": ("Blocked", theme.ERROR),
    "expired": ("Expired", theme.WARNING),
    "needs_input": ("Needs your input", theme.WARNING),
    "unknown": ("Outcome unknown", theme.ERROR),
    ProviderState.SERVER_UNAVAILABLE.value: ("Server unavailable", theme.ERROR),
    ProviderState.MODEL_MISSING.value: ("Model missing", theme.ERROR),
    ProviderState.MODEL_UNVERIFIED.value: ("Model not verified", theme.ERROR),
    ProviderState.UNLOADED.value: ("Available (model not loaded)", theme.CYAN),
    ProviderState.READY.value: ("Ready", theme.SUCCESS),
    ProviderState.ERROR.value: ("Error", theme.ERROR),
}


class SundayApp(ctk.CTk):
    def __init__(
        self,
        settings: Settings,
        *,
        session: ChatSession | None = None,
        start_health_check: bool = True,
    ) -> None:
        ctk.set_appearance_mode("dark")
        super().__init__()
        self.settings = settings
        self.session = session or ChatSession(create_provider(settings), settings)
        self.provider = self.session.provider
        self._family = theme.pick_font()
        self._ui_events: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._active_request_id: str | None = None
        self._active_user_text: str | None = None
        self._received_chunks = False
        self._health_check_inflight = False
        self._closing = False
        self._pump_job: str | None = None
        self._status_key = "checking"
        self._transcript_chars = 0
        self.mode = "chat"
        self.agent = AgentTaskManager(settings, self.provider)
        self._known_task_ids: set[str] = set()
        self._approval_dialog: ApprovalDialog | None = None
        self._agent_notice_shown = False

        self.title("SUNDAY — Local Chat & Agent Preview (Phase 2.1)")
        self.geometry("980x720")
        self.minsize(760, 560)
        self.configure(fg_color=theme.BG)

        self._build_layout()
        self._refresh_controls()
        if start_health_check:
            self.start_health_check()
        else:
            self._set_status("checking", "Not checked yet.")
        self._pump_job = self.after(PUMP_INTERVAL_MS, self._pump)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", self._on_escape)

    # ------------------------------------------------------------------ layout
    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color=theme.PANEL, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header,
            text="SUNDAY",
            font=(self._family, 24, "bold"),
            text_color=theme.CYAN,
        ).grid(row=0, column=0, padx=(18, 14), pady=(12, 2), sticky="w")

        self.provider_label = ctk.CTkLabel(
            header,
            text=self.provider.display_name,
            font=(self._family, 13),
            text_color=theme.TEXT,
            anchor="w",
        )
        self.provider_label.grid(row=0, column=1, padx=6, pady=(12, 2), sticky="w")

        self.mode_switch = ctk.CTkSegmentedButton(
            header,
            values=["Chat", "Agent Preview"],
            command=self._on_mode_change,
            font=(self._family, 12, "bold"),
        )
        self.mode_switch.set("Chat")
        self.mode_switch.grid(row=0, column=2, padx=6, pady=(8, 2), sticky="e")

        self.retry_button = self._make_button(header, "Retry", self.start_health_check, width=92)
        self.retry_button.grid(row=0, column=3, padx=(6, 18), pady=(8, 2), sticky="e")

        self.status_label = ctk.CTkLabel(
            header,
            text="Checking…",
            font=(self._family, 13, "bold"),
            text_color=theme.MUTED,
            anchor="w",
        )
        self.status_label.grid(row=1, column=0, columnspan=2, padx=(18, 6), pady=(0, 2), sticky="w")

        self.sim_badge = ctk.CTkLabel(
            header,
            text="SIMULATION ONLY",
            font=(self._family, 12, "bold"),
            text_color=theme.WARNING,
        )
        self.sim_badge.grid(row=1, column=2, columnspan=2, padx=(6, 18), pady=(0, 2), sticky="e")
        self.sim_badge.grid_remove()

        self.status_detail = ctk.CTkLabel(
            header,
            text="",
            font=(self._family, 12),
            text_color=theme.MUTED,
            anchor="w",
            justify="left",
        )
        self.status_detail.grid(
            row=2, column=0, columnspan=4, padx=(18, 18), pady=(0, 10), sticky="w"
        )

        self.transcript = ctk.CTkTextbox(
            self,
            font=(self._family, 14),
            wrap="word",
            fg_color=theme.PANEL,
            text_color=theme.TEXT,
            border_width=1,
            border_color=theme.BORDER,
            corner_radius=10,
            activate_scrollbars=True,
        )
        self.transcript.grid(row=1, column=0, sticky="nsew", padx=14, pady=(12, 6))
        self.transcript.configure(state="disabled")
        self._configure_tags()

        self.activity_panel = ActivityPanel(self, self._family)
        self.activity_panel.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 6))
        self.activity_panel.grid_remove()

        self.error_label = ctk.CTkLabel(
            self,
            text="",
            font=(self._family, 12),
            text_color=theme.ERROR,
            anchor="w",
            justify="left",
            wraplength=900,
        )
        self.error_label.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 4))

        composer_frame = ctk.CTkFrame(self, fg_color=theme.PANEL_ALT, corner_radius=10)
        composer_frame.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 6))
        composer_frame.grid_columnconfigure(0, weight=1)

        self.composer = ctk.CTkTextbox(
            composer_frame,
            height=88,
            font=(self._family, 14),
            wrap="word",
            fg_color=theme.PANEL_ALT,
            text_color=theme.TEXT,
            border_width=1,
            border_color=theme.BORDER,
            corner_radius=8,
        )
        self.composer.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        self.composer.bind("<Return>", self._on_return)
        self.composer.bind("<Shift-Return>", self._on_shift_return)

        controls = ctk.CTkFrame(self, fg_color=theme.BG)
        controls.grid(row=5, column=0, sticky="ew", padx=14, pady=(0, 12))
        controls.grid_columnconfigure(3, weight=1)

        self.send_button = self._make_button(controls, "Send", self._on_send, width=96, accent=True)
        self.send_button.grid(row=0, column=0, padx=(0, 8))

        self.stop_button = self._make_button(controls, "Stop", self._on_stop, width=96)
        self.stop_button.grid(row=0, column=1, padx=(0, 8))

        self.clear_button = self._make_button(controls, "Clear Chat", self._on_clear, width=116)
        self.clear_button.grid(row=0, column=2, padx=(0, 8))

        self.hint_label = ctk.CTkLabel(
            controls,
            text="Enter to send · Shift+Enter for new line · Chat only",
            font=(self._family, 12),
            text_color=theme.MUTED,
        )
        self.hint_label.grid(row=0, column=3, sticky="e")

    def _make_button(
        self,
        parent: Any,
        text: str,
        command: Any,
        *,
        width: int = 100,
        accent: bool = False,
    ) -> ctk.CTkButton:
        button = ctk.CTkButton(
            parent,
            text=text,
            command=command,
            width=width,
            height=36,
            corner_radius=8,
            border_width=2,
            border_color=theme.BORDER,
            fg_color=theme.CYAN if accent else theme.PANEL,
            hover_color=theme.CYAN_DARK if accent else theme.BORDER,
            text_color="#06121F" if accent else theme.TEXT,
            font=(self._family, 13, "bold"),
        )
        button.bind("<FocusIn>", lambda _e, b=button: b.configure(border_color=theme.CYAN))
        button.bind("<FocusOut>", lambda _e, b=button: b.configure(border_color=theme.BORDER))
        return button

    def _configure_tags(self) -> None:
        # CTkTextbox forbids per-tag fonts (scaling); labels use colour only.
        tb = self.transcript
        tb.tag_config("user_label", foreground=theme.CYAN)
        tb.tag_config("assistant_label", foreground=theme.SUCCESS)
        tb.tag_config("body", foreground=theme.TEXT)
        tb.tag_config("warning", foreground=theme.WARNING)
        tb.tag_config("error", foreground=theme.ERROR)
        tb.tag_config("empty_hint", foreground=theme.MUTED)
        tb.tag_config("task_header", foreground=theme.CYAN)
        tb.tag_config("task_body", foreground=theme.MUTED)
        tb.tag_config("task_state", foreground=theme.MUTED)
        tb.tag_config("task_ok", foreground=theme.SUCCESS)
        tb.tag_config("task_warn", foreground=theme.WARNING)
        tb.tag_config("task_final", foreground=theme.TEXT)
        self._append_transcript(
            "Text chat only — SUNDAY cannot open apps, run commands or access files.\n",
            ("empty_hint",),
        )

    # -------------------------------------------------------------- transcript
    def _append_transcript(self, text: str, tags: tuple[str, ...] = ()) -> None:
        if not text:
            return
        tb = self.transcript
        at_bottom = tb.yview()[1] >= 0.999
        top = tb.yview()[0]
        tb.configure(state="normal")
        tb.insert("end", text, tags)
        self._transcript_chars += len(text)
        if self._transcript_chars > MAX_TRANSCRIPT_CHARS:
            lines = int(tb.index("end-1c").split(".")[0])
            remove_to = max(2, lines // 2)
            removed = tb.get("1.0", f"{remove_to}.0")
            tb.delete("1.0", f"{remove_to}.0")
            self._transcript_chars -= len(removed)
        tb.configure(state="disabled")
        if at_bottom:
            tb.see("end")
        else:
            tb.yview_moveto(top)

    def transcript_text(self) -> str:
        return str(self.transcript.get("1.0", "end-1c"))

    # ------------------------------------------------------------------ status
    def _set_status(self, key: str, detail: str | None = None) -> None:
        self._status_key = key
        label, color = STATUS_LABELS.get(key, (key, theme.MUTED))
        self.status_label.configure(text=f"Status: {label}", text_color=color)
        if detail is not None:
            self.status_detail.configure(text=detail)

    def _show_error(self, message: str) -> None:
        self.error_label.configure(text=message)

    def _clear_error(self) -> None:
        self.error_label.configure(text="")

    def start_health_check(self) -> None:
        if (
            self._closing
            or self._health_check_inflight
            or self.session.is_busy
            or self.agent.is_busy
        ):
            return
        self._health_check_inflight = True
        self._set_status("checking", "Checking Ollama and model availability…")
        provider = self.provider

        def worker() -> None:
            try:
                status = provider.check_status()
            except Exception:  # noqa: BLE001 - health check must never crash UI
                status = ProviderStatus(
                    state=ProviderState.ERROR, detail="Health check failed unexpectedly."
                )
            self._ui_events.put(("health", status))

        threading.Thread(target=worker, name="sunday-health", daemon=True).start()

    def _apply_health(self, status: ProviderStatus) -> None:
        self._health_check_inflight = False
        if self._closing or self.session.is_busy or self.agent.is_busy:
            return  # a generation owns the status label
        self._set_status(status.state.value, status.detail)

    # ------------------------------------------------------------------ actions
    def _on_return(self, _event: Any) -> str:
        self._on_send()
        return "break"

    def _on_shift_return(self, _event: Any) -> None:
        # Let the default Text binding insert the newline.
        return None

    def _on_send(self) -> None:
        if self._closing or self.session.is_busy or self.agent.is_busy:
            return
        if self.mode == "agent":
            self._on_agent_send()
            return
        text = str(self.composer.get("1.0", "end-1c"))
        if not text.strip():
            return
        self._clear_error()
        try:
            request_id = self.session.send(text)
        except (EmptyMessageError, SessionBusyError, ContextBudgetError) as exc:
            self._show_error(str(exc))
            return
        except Exception:  # noqa: BLE001 - config/provider construction errors are shown
            self._show_error("Could not start the request. Check the provider configuration.")
            return
        self._active_request_id = request_id
        self._active_user_text = text
        self._received_chunks = False
        self._append_transcript("\nYou\n", ("user_label",))
        self._append_transcript(text.rstrip("\n") + "\n", ("body",))
        self._append_transcript("\nSUNDAY\n", ("assistant_label",))
        self.composer.delete("1.0", "end")
        self._set_status("generating", "Waiting for the local model…")
        self._refresh_controls()

    def _on_stop(self) -> None:
        stopped = False
        if self.session.is_busy:
            stopped = self.session.cancel() or stopped
        if self.agent.is_busy:
            stopped = self.agent.cancel() or stopped
        if stopped:
            self._set_status("stopping", "Cancelling…")
            self._refresh_controls()

    def _on_escape(self, _event: Any) -> str | None:
        if self.session.is_busy or self.agent.is_busy:
            self._on_stop()
            return "break"
        return None

    def _on_clear(self) -> None:
        self.session.clear()
        self.agent.clear()
        self._known_task_ids.clear()
        self.activity_panel.clear()
        if self._approval_dialog is not None:
            self._approval_dialog.destroy()
            self._approval_dialog = None
        self._active_request_id = None
        self._active_user_text = None
        self._received_chunks = False
        self._agent_notice_shown = False
        self._transcript_chars = 0
        self.transcript.configure(state="normal")
        self.transcript.delete("1.0", "end")
        self.transcript.configure(state="disabled")
        self._append_transcript("Chat cleared. In-memory context was removed.\n", ("empty_hint",))
        self._clear_error()
        if self.session.is_busy or self.agent.is_busy:
            self._set_status("stopping", "Discarding the cancelled reply…")
        self._refresh_controls()

    def _refresh_controls(self) -> None:
        busy = self.session.is_busy or self.agent.is_busy
        if not busy and self._status_key == "stopping":
            self._set_status("cancelled", "Client stream closed; the server may still finish.")
        self.send_button.configure(state="disabled" if busy else "normal")
        stop_enabled = (
            self.session.is_busy and self._active_request_id is not None
        ) or self.agent.is_busy
        self.stop_button.configure(state="normal" if stop_enabled else "disabled")
        self.retry_button.configure(
            state="disabled" if (busy or self._health_check_inflight) else "normal"
        )

    # -------------------------------------------------------------------- agent
    def _on_mode_change(self, value: str) -> None:
        if self.session.is_busy or self.agent.is_busy:
            self.mode_switch.set("Chat" if self.mode == "chat" else "Agent Preview")
            self._show_error("Wait for the current task to finish before switching modes.")
            return
        self.mode = "agent" if value == "Agent Preview" else "chat"
        if self.mode == "agent":
            self.sim_badge.grid()
            self.activity_panel.grid()
            self.hint_label.configure(
                text="Enter to send · Shift+Enter for new line · Simulation only"
            )
            if not self._agent_notice_shown:
                self._append_transcript(
                    "\nAgent Preview — simulated tools only. No real applications, files, "
                    "settings or power actions are changed.\n",
                    ("warning",),
                )
                self._agent_notice_shown = True
            self._render_activity_history()
            self._set_status(self._status_key, "Agent Preview: simulated tools only.")
        else:
            self.sim_badge.grid_remove()
            self.activity_panel.grid_remove()
            self.hint_label.configure(text="Enter to send · Shift+Enter for new line · Chat only")
            self._set_status(self._status_key, "Chat mode.")

    def _on_agent_send(self) -> None:
        text = str(self.composer.get("1.0", "end-1c"))
        if not text.strip():
            return
        self._clear_error()
        try:
            task = self.agent.submit(text, history=tuple(self.session.history_snapshot()[-4:]))
        except (EmptyMessageError, TaskBusyError) as exc:
            self._show_error(str(exc))
            return
        self._known_task_ids.add(task.task_id)
        self._append_transcript(task_header(task), ("task_header",))
        self.composer.delete("1.0", "end")
        self._set_status("generating", "Agent Preview is interpreting the request…")
        self._refresh_controls()

    def _handle_agent_event(self, event: Any) -> None:
        if event.task_id not in self._known_task_ids:
            return  # stale event from a cleared or older task
        if event.kind == "activity":
            try:
                self.activity_panel.add(ActivityRecord.model_validate(event.data))
            except ValueError:
                return
            return
        if event.kind == "approval":
            try:
                request = ApprovalRequest.model_validate(event.data)
            except ValueError:
                return
            self._open_approval_dialog(request)
            return
        if event.kind == "state" and event.state is not None:
            if event.state in (
                TaskState.WAITING_APPROVAL,
                TaskState.WAITING_CLARIFICATION,
                TaskState.COMPLETED,
                TaskState.PARTIAL,
                TaskState.FAILED,
                TaskState.BLOCKED,
                TaskState.CANCELLED,
                TaskState.EXPIRED,
                TaskState.UNKNOWN_OUTCOME,
            ):
                tag = "task_ok" if event.state == TaskState.COMPLETED else "task_warn"
                label = event.state.value.replace("_", " ").title()
                self._append_transcript(f"Status: {label}\n", (tag,))
            return
        if event.kind == "step":
            status = str(event.data.get("status", ""))
            tag = "task_ok" if status in ("verified", "simulated") else "task_warn"
            self._append_transcript(event.message + "\n", (tag,))
            return
        if event.kind == "final":
            if self._approval_dialog is not None:
                self._approval_dialog.destroy()
                self._approval_dialog = None
            self._append_transcript(f"Result: {event.message}\n\n", ("task_final",))
            status_key = {
                TaskState.COMPLETED: "ready",
                TaskState.PARTIAL: "partial",
                TaskState.BLOCKED: "blocked",
                TaskState.EXPIRED: "expired",
                TaskState.FAILED: "error",
                TaskState.UNKNOWN_OUTCOME: "unknown",
                TaskState.WAITING_CLARIFICATION: "needs_input",
            }.get(event.state, "cancelled")
            self._set_status(status_key, "Agent Preview task finished.")
            self._refresh_controls()

    def _open_approval_dialog(self, request: ApprovalRequest) -> None:
        if self._approval_dialog is not None:
            return
        self._approval_dialog = ApprovalDialog(
            self, request, self._on_approval_decision, self._family
        )

    def _on_approval_decision(self, approval_id: str, outcome: ApprovalOutcome) -> None:
        self._approval_dialog = None
        try:
            self.agent.decide_approval(approval_id, outcome)
        except ApprovalError as exc:
            self._show_error(str(exc))
            return
        self._append_transcript(
            f"Approval decision: {outcome.value} ({approval_id}).\n", ("task_state",)
        )

    def _render_activity_history(self) -> None:
        self.activity_panel.clear()
        for record in self.agent.activity_snapshot():
            self.activity_panel.add(record)

    # -------------------------------------------------------------------- pump
    def _pump(self) -> None:
        if self._closing:
            return
        self._drain_ui_events()
        self._drain_session_events()
        self._drain_agent_events()
        self._refresh_controls()
        if not self._closing:
            self._pump_job = self.after(PUMP_INTERVAL_MS, self._pump)

    def _drain_agent_events(self) -> None:
        while True:
            try:
                event = self.agent.events.get_nowait()
            except queue.Empty:
                return
            self._handle_agent_event(event)

    def _drain_ui_events(self) -> None:
        while True:
            try:
                kind, payload = self._ui_events.get_nowait()
            except queue.Empty:
                return
            if kind == "health":
                self._apply_health(payload)

    def _drain_session_events(self) -> None:
        chunks: list[str] = []
        final_event: SessionEvent | None = None
        while True:
            try:
                event = self.session.events.get_nowait()
            except queue.Empty:
                break
            if event.request_id != self._active_request_id:
                continue  # stale event from a cancelled/cleared request
            if event.kind == "chunk":
                chunks.append(event.text)
                self._received_chunks = True
            else:
                final_event = event
        if chunks:
            self._append_transcript("".join(chunks), ("body",))
        if final_event is not None:
            self._handle_final_event(final_event)

    def _handle_final_event(self, event: SessionEvent) -> None:
        user_text = self._active_user_text
        self._active_request_id = None
        self._active_user_text = None
        if event.kind == "done" and not event.interrupted:
            self._set_status("ready", "Reply complete.")
        elif event.kind == "done" and event.interrupted:
            self._append_transcript(
                "\n[Incomplete reply — stopped before completion; not saved to context.]\n",
                ("warning",),
            )
            self._set_status("cancelled", "Client stream closed; the server may still finish.")
        else:
            if event.interrupted:
                self._append_transcript(
                    "\n[Incomplete reply — interrupted by error; not saved to context.]\n",
                    ("warning",),
                )
            else:
                self._append_transcript(f"Error: {event.message}\n", ("error",))
            self._show_error(event.message)
            self._set_status("error", "Request failed. Press Retry to check the connection.")
            if user_text and not str(self.composer.get("1.0", "end-1c")).strip():
                self.composer.insert("1.0", user_text)
        self._refresh_controls()

    # ------------------------------------------------------------------- close
    def close(self) -> None:
        if self._closing:
            return
        self._closing = True
        if self._pump_job is not None:
            try:
                self.after_cancel(self._pump_job)
            except Exception:  # noqa: BLE001 - window may already be destroyed
                self._pump_job = None
        self.session.close()
        self.agent.close()
        try:
            self.destroy()
        except Exception:  # noqa: BLE001 - already destroyed
            return
