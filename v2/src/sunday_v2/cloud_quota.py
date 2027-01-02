"""Development-only durable admission ledger, not a hosted billing authority."""
from __future__ import annotations

import math
import sqlite3
from pathlib import Path
from time import time
from collections.abc import Callable

_APP_ID = 0x53445133


class QuotaDenied(RuntimeError):
    """No provider request may occur."""


class QuotaLedger:
    """Owner-bound, fixed UTC minute/day windows; charge conservatively before dispatch."""

    def __init__(self, path: Path, *, owner: str, day_requests: int = 20,
                 minute_requests: int = 2, day_units: int = 40_000,
                 clock: Callable[[], float] = time):
        if (not path.is_absolute() or path.is_symlink() or not path.parent.is_dir()
                or not owner or len(owner) > 64 or not owner.isascii()
                or any(type(n) is not int or n <= 0 for n in
                       (day_requests, minute_requests, day_units))):
            raise ValueError("Invalid private quota configuration.")
        self.path, self.owner, self.clock = path, owner, clock
        self.day_requests, self.minute_requests, self.day_units = day_requests, minute_requests, day_units
        try:
            with self._connect() as c:
                c.execute("BEGIN IMMEDIATE")
                app_id = c.execute("PRAGMA application_id").fetchone()[0]
                tables = c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                if app_id == 0 and not tables:
                    c.execute(f"PRAGMA application_id={_APP_ID}")
                    c.execute("PRAGMA user_version=1")
                    c.execute("""CREATE TABLE admission (
                        owner TEXT PRIMARY KEY, last_time REAL NOT NULL,
                        day INTEGER NOT NULL, minute INTEGER NOT NULL,
                        day_count INTEGER NOT NULL CHECK(day_count>=0),
                        minute_count INTEGER NOT NULL CHECK(minute_count>=0),
                        units INTEGER NOT NULL CHECK(units>=0),
                        day_limit INTEGER NOT NULL, minute_limit INTEGER NOT NULL,
                        unit_limit INTEGER NOT NULL)""")
                    c.execute("INSERT INTO admission VALUES (?,0,-1,-1,0,0,0,?,?,?)",
                              (owner, day_requests, minute_requests, day_units))
                self._identity(c)
        except sqlite3.Error:
            raise QuotaDenied("Quota storage unavailable.") from None

    def _connect(self):
        from contextlib import closing, contextmanager

        @contextmanager
        def connection():
            with closing(sqlite3.connect(self.path, timeout=5)) as c:
                c.execute("PRAGMA synchronous=FULL")
                with c:
                    yield c
        return connection()

    def _identity(self, c):
        if (c.execute("PRAGMA application_id").fetchone()[0] != _APP_ID
                or c.execute("PRAGMA user_version").fetchone()[0] != 1):
            raise QuotaDenied("Unknown admission storage.")
        row = c.execute("SELECT * FROM admission").fetchall()
        if len(row) != 1 or row[0][0] != self.owner:
            raise QuotaDenied("Wrong admission owner.")
        if tuple(row[0][7:]) != (self.day_requests, self.minute_requests, self.day_units):
            raise QuotaDenied("Admission configuration mismatch.")
        return row[0][:7]

    def reserve(self, units: int) -> None:
        """Count every attempted call; never refund on an unknown/failed outcome."""
        if type(units) is not int or units <= 0:
            raise QuotaDenied("Invalid admission reservation.")
        try:
            now = self.clock()
            if type(now) not in (float, int) or not math.isfinite(now) or now < 0:
                raise QuotaDenied("Invalid admission clock.")
            with self._connect() as c:
                c.execute("BEGIN IMMEDIATE")
                _, last, old_day, old_minute, dc, mc, total = self._identity(c)
                if now < last:
                    raise QuotaDenied("Admission clock moved backwards.")
                day, minute = int(now // 86400), int(now // 60)
                if day != old_day:
                    dc, total = 0, 0
                if minute != old_minute:
                    mc = 0
                if dc >= self.day_requests or mc >= self.minute_requests or total + units > self.day_units:
                    # Persist high-water mark even on denied attempts.
                    c.execute("UPDATE admission SET last_time=? WHERE owner=?", (now, self.owner))
                    c.commit()
                    raise QuotaDenied("Development request budget exhausted.")
                c.execute("UPDATE admission SET last_time=?, day=?, minute=?, day_count=?, "
                          "minute_count=?, units=? WHERE owner=?",
                          (now, day, minute, dc + 1, mc + 1, total + units, self.owner))
        except sqlite3.Error:
            raise QuotaDenied("Quota storage unavailable.") from None
