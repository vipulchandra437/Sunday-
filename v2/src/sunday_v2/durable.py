"""Versioned SQLite simulation journal; deliberately no external actions.

The fixture mutation and verified receipt commit in the same transaction.
This atomicity does not transfer to Windows or other external executors.
"""
from __future__ import annotations

import json
import math
import re
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from time import time
from uuid import uuid4

from sunday_v2.contracts import Plan, TaskView
from sunday_v2.simulation import CapacityExceeded, InvalidState, UnknownTask, plan_command

SCHEMA_VERSION = 1
APPLICATION_ID = 0x53444E32
_APPS = ("Calculator", "Notepad")
_OWNER = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")

_SCHEMA = (
    """CREATE TABLE metadata(
        id INTEGER PRIMARY KEY CHECK(id=1),
        owner TEXT NOT NULL,
        last_clock REAL NOT NULL)""",
    """CREATE TABLE fixture(
        id INTEGER PRIMARY KEY CHECK(id=1),
        focused TEXT CHECK(focused IN ('Calculator','Notepad') OR focused IS NULL),
        dispatch_count INTEGER NOT NULL CHECK(dispatch_count>=0))""",
    """CREATE TABLE tasks(
        task_id TEXT PRIMARY KEY,
        schema_version INTEGER NOT NULL CHECK(schema_version=1),
        owner TEXT NOT NULL,
        action TEXT NOT NULL CHECK(action IN ('window.list','app.focus')),
        target TEXT,
        created REAL NOT NULL,
        expires REAL NOT NULL CHECK(expires>created),
        state TEXT NOT NULL CHECK(state IN ('preview','completed','cancelled','expired','failed')),
        verified INTEGER NOT NULL DEFAULT 0 CHECK(verified IN (0,1)),
        receipt TEXT,
        CHECK((action='window.list' AND target IS NULL) OR
              (action='app.focus' AND target IN ('Calculator','Notepad') AND target IS NOT NULL)),
        CHECK((state='completed' AND verified=1 AND receipt IS NOT NULL) OR
              (state!='completed' AND verified=0 AND receipt IS NULL)))""",
    "CREATE INDEX tasks_owner_state ON tasks(owner,state,expires)",
    """CREATE TABLE events(
        event_id INTEGER PRIMARY KEY,
        task_id TEXT NOT NULL REFERENCES tasks(task_id),
        kind TEXT NOT NULL CHECK(kind IN ('preview','completed','cancelled','expired','failed')),
        observed_at REAL NOT NULL,
        UNIQUE(task_id,kind))""",
)


class StorageUnavailable(RuntimeError):
    """A redacted storage/configuration failure."""


class DurableSimulationService:
    """Single-owner local prototype, one SQLite transaction per operation."""

    def __init__(self, path: str | Path, *, owner_id: str, ttl: int = 120,
                 capacity: int = 128, clock: Callable[[], float] = time) -> None:
        self._path = Path(path)
        if (not self._path.is_absolute() or self._path.is_symlink()
                or not self._path.parent.is_dir() or not _OWNER.fullmatch(owner_id)
                or type(ttl) is not int or not 0 < ttl <= 3600
                or type(capacity) is not int or not 0 < capacity <= 10000):
            raise ValueError("Invalid private simulation storage configuration.")
        self._owner, self._ttl, self._capacity, self._clock = owner_id, ttl, capacity, clock
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        c = sqlite3.connect(self._path, timeout=5.0, isolation_level=None)
        try:
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA foreign_keys=ON")
            c.execute("PRAGMA synchronous=FULL")
        except BaseException:
            c.close()
            raise
        return c

    def _now(self) -> float:
        now = float(self._clock())
        if not math.isfinite(now) or now < 0:
            raise StorageUnavailable("Invalid storage clock.")
        return now

    def _check_identity(self, c: sqlite3.Connection) -> None:
        if (c.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID
                or c.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION):
            raise StorageUnavailable("Unsupported simulation storage schema.")
        row = c.execute("SELECT owner FROM metadata WHERE id=1").fetchone()
        if row is None or row["owner"] != self._owner:
            raise StorageUnavailable("Simulation storage owner mismatch.")

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        c = None
        try:
            c = self._connect()
            c.execute("BEGIN IMMEDIATE")
            self._check_identity(c)
            yield c
            c.commit()
        except sqlite3.Error:
            if c is not None and c.in_transaction:
                c.rollback()
            raise StorageUnavailable("Simulation storage unavailable.") from None
        except BaseException:
            if c is not None and c.in_transaction:
                c.rollback()
            raise
        finally:
            if c is not None:
                c.close()

    def _initialize(self) -> None:
        c = None
        try:
            c = self._connect()
            c.execute("BEGIN IMMEDIATE")
            version = c.execute("PRAGMA user_version").fetchone()[0]
            app_id = c.execute("PRAGMA application_id").fetchone()[0]
            if version == 0 and app_id == 0:
                if c.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
                    raise StorageUnavailable("Refusing to initialize an unrelated database.")
                for statement in _SCHEMA:
                    c.execute(statement)
                c.execute("INSERT INTO metadata VALUES(1,?,?)", (self._owner, self._now()))
                c.execute("INSERT INTO fixture VALUES(1,NULL,0)")
                c.execute(f"PRAGMA application_id={APPLICATION_ID}")
                c.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
            self._check_identity(c)
            c.commit()
            if c.execute("PRAGMA journal_mode=WAL").fetchone()[0].lower() != "wal":
                raise StorageUnavailable("WAL is unavailable for simulation storage.")
        except sqlite3.Error:
            if c is not None and c.in_transaction:
                c.rollback()
            raise StorageUnavailable("Unable to initialize simulation storage.") from None
        except BaseException:
            if c is not None and c.in_transaction:
                c.rollback()
            raise
        finally:
            if c is not None:
                c.close()

    def _expire(self, c: sqlite3.Connection) -> tuple[float, bool]:
        now = self._now()
        previous = c.execute("SELECT last_clock FROM metadata WHERE id=1").fetchone()[0]
        # A backward clock jump cannot extend an authorization window. Conservatively
        # expire all previews, while retaining the high-water mark across restarts.
        effective = max(now, previous)
        rollback = now < previous
        rows = c.execute(
            "SELECT task_id FROM tasks WHERE owner=? AND state='preview' AND (expires<=? OR ?)",
            (self._owner, effective, rollback),
        ).fetchall()
        for row in rows:
            self._transition(c, row["task_id"], "expired", effective)
        c.execute("UPDATE metadata SET last_clock=? WHERE id=1", (effective,))
        return effective, rollback

    def _transition(self, c: sqlite3.Connection, task_id: str, state: str, now: float,
                    receipt: dict[str, object] | None = None) -> None:
        result = c.execute(
            "UPDATE tasks SET state=?,verified=?,receipt=? WHERE task_id=? AND owner=? AND state='preview'",
            (state, int(state == "completed"),
             json.dumps(receipt, separators=(",", ":")) if receipt is not None else None,
             task_id, self._owner),
        )
        if result.rowcount != 1:
            raise StorageUnavailable("Invalid durable task transition.")
        c.execute("INSERT INTO events(task_id,kind,observed_at) VALUES(?,?,?)",
                  (task_id, state, now))

    def _row(self, c: sqlite3.Connection, task_id: str) -> sqlite3.Row:
        row = c.execute("SELECT * FROM tasks WHERE task_id=? AND owner=?",
                        (task_id, self._owner)).fetchone()
        if row is None:
            raise UnknownTask("Unknown task.")
        return row

    @staticmethod
    def _view(row: sqlite3.Row, now: float) -> TaskView:
        try:
            if row["schema_version"] != SCHEMA_VERSION:
                raise ValueError("Unsupported plan version.")
            return TaskView(task_id=row["task_id"], state=row["state"],
                            plan=Plan(action=row["action"], target=row["target"]),
                            expires_in_seconds=max(0, int(row["expires"] - now)),
                            verified=bool(row["verified"]),
                            result=json.loads(row["receipt"]) if row["receipt"] else None)
        except (ValueError, TypeError):
            raise StorageUnavailable("Invalid stored simulation receipt.") from None

    def preview(self, command: str) -> TaskView:
        plan = plan_command(command)
        full = False
        with self._transaction() as c:
            now, rollback = self._expire(c)
            if not rollback:
                count = c.execute("SELECT COUNT(*) FROM tasks WHERE owner=?", (self._owner,)).fetchone()[0]
                full = count >= self._capacity
                if not full:
                    task_id = uuid4().hex
                    c.execute(
                        """INSERT INTO tasks(task_id,schema_version,owner,action,target,created,expires,state)
                           VALUES(?,?,?,?,?,?,?,'preview')""",
                        (task_id, SCHEMA_VERSION, self._owner, plan.action, plan.target, now, now+self._ttl),
                    )
                    c.execute("INSERT INTO events(task_id,kind,observed_at) VALUES(?,'preview',?)",
                              (task_id, now))
                    return self._view(self._row(c, task_id), now)
        # Commit expiry/watermark even when refusing a new preview.
        if rollback:
            raise InvalidState("Clock moved backward; cannot create a new preview.")
        if full:
            raise CapacityExceeded("Simulation journal is full.")
        raise StorageUnavailable("Unable to create simulation preview.")

    def status(self, task_id: str) -> TaskView:
        with self._transaction() as c:
            now, _ = self._expire(c)
            return self._view(self._row(c, task_id), now)

    def check_ready(self) -> None:
        """Check the private journal, not a claim about cloud or device health."""
        with self._transaction() as c:
            if c.execute("SELECT id FROM fixture WHERE id=1").fetchone() is None:
                raise StorageUnavailable("Missing simulation fixture.")
            c.execute("SELECT task_id FROM tasks LIMIT 1")
            c.execute("SELECT event_id FROM events LIMIT 1")

    def list_tasks(self) -> list[TaskView]:
        """A bounded recovery view; no raw user text or secrets."""
        with self._transaction() as c:
            now, _ = self._expire(c)
            rows = c.execute("SELECT * FROM tasks WHERE owner=? ORDER BY created DESC,task_id",
                             (self._owner,)).fetchall()
            return [self._view(row, now) for row in rows]

    @staticmethod
    def _dispatch(c: sqlite3.Connection, plan: Plan) -> dict[str, object]:
        c.execute("UPDATE fixture SET dispatch_count=dispatch_count+1 WHERE id=1")
        if plan.action == "window.list":
            return {"apps": list(_APPS)}
        c.execute("UPDATE fixture SET focused=? WHERE id=1", (plan.target,))
        return {"focused": plan.target}

    @staticmethod
    def _verify(c: sqlite3.Connection, plan: Plan, result: dict[str, object]) -> bool:
        if plan.action == "window.list":
            return result == {"apps": list(_APPS)}
        focused = c.execute("SELECT focused FROM fixture WHERE id=1").fetchone()[0]
        return focused == plan.target and result == {"focused": focused}

    def execute(self, task_id: str) -> TaskView:
        conflict = False
        with self._transaction() as c:
            now, _ = self._expire(c)
            row = self._row(c, task_id)
            if row["state"] == "completed":
                return self._view(row, now)
            if row["state"] != "preview":
                # Commit expiry/watermark before returning a state conflict.
                conflict = True
            else:
                plan = self._view(row, now).plan
                # The fixture is part of the same DB. Any verification failure
                # rolls back its mutation before recording failure. A process
                # crash before commit rolls back the entire unit of work.
                c.execute("SAVEPOINT simulation")
                try:
                    result = self._dispatch(c, plan)
                    if not self._verify(c, plan, result):
                        raise ValueError("Unverified simulation outcome.")
                    c.execute("RELEASE simulation")
                except sqlite3.Error:
                    raise
                except Exception:
                    c.execute("ROLLBACK TO simulation")
                    c.execute("RELEASE simulation")
                    self._transition(c, task_id, "failed", now)
                else:
                    self._transition(c, task_id, "completed", now, result)
            view = self._view(self._row(c, task_id), now)
        if conflict:
            raise InvalidState("Task is not executable.")
        return view

    def cancel(self, task_id: str) -> TaskView:
        conflict = False
        with self._transaction() as c:
            now, _ = self._expire(c)
            row = self._row(c, task_id)
            if row["state"] == "preview":
                self._transition(c, task_id, "cancelled", now)
            elif row["state"] != "cancelled":
                conflict = True
            view = self._view(self._row(c, task_id), now)
        if conflict:
            raise InvalidState("Task is no longer cancellable.")
        return view
