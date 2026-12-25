"""Task store (SQLite): active / queued / done tasks, notes and history."""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

STATUS_CHOICES = frozenset(
    {"active", "done", "queued", "planning", "running", "verifying", "completed", "failed", "stopped", "waiting_for_approval"}
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN (
    'active', 'done', 'queued', 'planning', 'running', 'verifying', 'completed', 'failed', 'stopped', 'waiting_for_approval'
  )),
  created REAL NOT NULL,
  updated REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS notes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id INTEGER,
  text TEXT NOT NULL,
  created REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id INTEGER,
  session TEXT,
  kind TEXT NOT NULL,
  text TEXT NOT NULL,
  created REAL NOT NULL
);
"""


@dataclass
class Task:
    id: int
    title: str
    status: str


class TaskStore:
    """`next_id`: where new task ids come from. The brain's Hub passes one
    counter to every app session, so a task id is never reused while the
    brain runs: an MCP client still polling an id from before a reconnect
    gets "unknown task", never a newer task with the same number (public
    #1039). Without it, ids count from 1 in this store (SQLite AUTOINCREMENT)."""

    def __init__(self, path: str | Path = ":memory:", session: str = "", next_id: Callable[[], int] | None = None):
        in_memory = str(path) == ":memory:"
        if not in_memory:
            # Private like the brain's control socket, which shares this folder.
            Path(path).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        # Step 1: Check for and migrate any old CHECK constraint before creating the table.
        self._migrate_old_constraint()
        # Step 2: Ensure table and schema exist (idempotent via IF NOT EXISTS).
        self.db.executescript(SCHEMA)
        # Step 3: Create in-memory index if needed.
        if in_memory:
            self.db.execute("CREATE INDEX notes_by_task ON notes(task_id)")
        self.session = session
        self.next_id = next_id

    def _migrate_old_constraint(self) -> None:
        """Detect and migrate the old CHECK constraint.

        The old CHECK allowed only ('active','queued','done').
        The new CHECK allows all 10 statuses.
        If the old constraint is detected, the table is recreated preserving data.

        Public #1178.
        """
        # Check if the tasks table exists at all.
        table_exists = False
        try:
            self.db.execute("SELECT status FROM tasks LIMIT 1")
            table_exists = True
        except sqlite3.OperationalError:
            # Table doesn't exist yet — nothing to migrate; SCHEMA will create it.
            return

        # Table exists: test if the old CHECK constraint is active.
        # We try inserting a status outside the old set ('planning').
        try:
            self.db.execute(
                "INSERT INTO tasks (id, title, status) VALUES (9999, 'migrate_test', 'planning')"
            )
            # Success means the new constraint is active; clean up the test row.
            self.db.execute("DELETE FROM tasks WHERE id = 9999")
            return  # No migration needed — already on new schema.
        except sqlite3.IntegrityError:
            pass  # Old constraint is active; fall through to migration.

        # --- Migrate: old constraint detected ---
        # 1. Save existing rows.
        old_rows = self.db.execute("SELECT id, title, status FROM tasks").fetchall()

        # 2. Rename old table.
        self.db.execute("ALTER TABLE tasks RENAME TO tasks_old")

        # 3. Create new table with the full new schema (idempotent since the old
        #    table is renamed away, so CREATE TABLE IF NOT EXISTS will create a fresh one).
        self.db.executescript(SCHEMA)

        # 4. Re-insert old rows. Their statuses ('active','queued','done') are all
        #    valid under the new constraint, so a simple INSERT works.
        now = time.time()
        for row in old_rows:
            task_id, title, status = row
            self.db.execute(
                "INSERT INTO tasks (id, title, status, created, updated) VALUES (?,?,?,?,?)",
                (task_id, title, status, now, now),
            )

        # 5. Drop the renamed old table.
        self.db.execute("DROP TABLE IF EXISTS tasks_old")

        # 6. Re-create the notes index for on-disk databases.
        try:
            db_path = str(self.db.path)
        except AttributeError:
            db_path = ""
        if db_path and not db_path.startswith(":memory:"):
            self.db.execute("CREATE INDEX IF NOT EXISTS notes_by_task ON notes(task_id)")

    def close(self) -> None:
        self.db.close()

    def _row(self, r) -> Task:
        return Task(r[0], r[1], r[2])

    def _validate_status(self, status: str) -> str:
        if status not in STATUS_CHOICES:
            raise ValueError(f"invalid status {status!r}; must be one of {STATUS_CHOICES}")
        return status

    def add(self, title: str, activate: bool = False) -> Task:
        now = time.time()
        # The id first: if asking for it fails, nothing has changed yet, and the
        # active task stays active (public #1178 review: a failed id used to
        # leave the active task queued in an open transaction the next write
        # committed).
        new_id = self.next_id() if self.next_id else None  # None: AUTOINCREMENT
        status = self._validate_status("queued")
        with self.db:  # one transaction: both changes, or neither
            if activate or self.active() is None:
                self._deactivate()
                status = self._validate_status("active")
            cur = self.db.execute(
                "INSERT INTO tasks (id, title, status, created, updated) VALUES (?,?,?,?,?)",
                (new_id, title, status, now, now),
            )
        self.log("task_add", title, cur.lastrowid)
        return Task(cur.lastrowid, title, status)

    def _deactivate(self) -> None:
        self.db.execute(
            "UPDATE tasks SET status='queued', updated=? WHERE status IN ('active', 'planning', 'running', 'verifying')",
            (time.time(),)
        )

    def activate(self, task_id: int) -> Task | None:
        if self.get(task_id) is None:
            return None
        self._deactivate()
        self.db.execute("UPDATE tasks SET status='active', updated=? WHERE id=?", (time.time(), task_id))
        self.db.commit()
        self.log("task_activate", "", task_id)
        return self.get(task_id)

    def done(self, task_id: int) -> Task | None:
        """Mark a task as done."""
        if self.get(task_id) is None:
            return None
        status = self._validate_status("done")
        self.db.execute(
            "UPDATE tasks SET status=?, updated=? WHERE id=?", (status, time.time(), task_id)
        )
        self.log("task_done", "", task_id)
        return self.get(task_id)

    def start_planning(self, task_id: int) -> Task | None:
        """Transition a task from queued to planning state."""
        if self.get(task_id) is None:
            return None
        self.db.execute("UPDATE tasks SET status='planning', updated=? WHERE id=?", (time.time(), task_id))
        self.db.commit()
        self.log("task_planning", "", task_id)
        return self.get(task_id)

    def start_running(self, task_id: int) -> Task | None:
        """Transition a task from planning to running state."""
        if self.get(task_id) is None:
            return None
        self.db.execute("UPDATE tasks SET status='running', updated=? WHERE id=?", (time.time(), task_id))
        self.db.commit()
        self.log("task_running", "", task_id)
        return self.get(task_id)

    def start_verifying(self, task_id: int) -> Task | None:
        """Transition a task from running to verifying state."""
        if self.get(task_id) is None:
            return None
        self.db.execute("UPDATE tasks SET status='verifying', updated=? WHERE id=?", (time.time(), task_id))
        self.db.commit()
        self.log("task_verifying", "", task_id)
        return self.get(task_id)

    def complete(self, task_id: int, summary: str | None = None) -> Task | None:
        """Mark a task as completed with an optional summary."""
        if self.get(task_id) is None:
            return None
        status = self._validate_status("completed")
        updates = [("status", status), ("updated", time.time())]
        if summary is not None:
            # Summary stored in notes or could be extended; for now just log it.
            pass
        self.db.execute(
            f"UPDATE tasks SET status=?, updated=? WHERE id=?", (status, time.time(), task_id)
        )
        self.log("task_completed", summary or "", task_id)
        return self.get(task_id)

    def mark_failed(self, task_id: int, error: str | None = None) -> Task | None:
        """Mark a task as failed with an optional error message."""
        if self.get(task_id) is None:
            return None
        status = self._validate_status("failed")
        self.db.execute(
            "UPDATE tasks SET status=?, updated=? WHERE id=?", (status, time.time(), task_id)
        )
        if error:
            self.log("task_failed", error, task_id)
        return self.get(task_id)

    def mark_stopped(self, task_id: int, reason: str | None = None) -> Task | None:
        """Mark a task as stopped with an optional reason."""
        if self.get(task_id) is None:
            return None
        status = self._validate_status("stopped")
        self.db.execute(
            "UPDATE tasks SET status=?, updated=? WHERE id=?", (status, time.time(), task_id)
        )
        if reason:
            self.log("task_stopped", reason, task_id)
        return self.get(task_id)

    def wait_approval(self, task_id: int) -> Task | None:
        """Mark a task as waiting for user approval."""
        if self.get(task_id) is None:
            return None
        status = self._validate_status("waiting_for_approval")
        self.db.execute(
            "UPDATE tasks SET status=?, updated=? WHERE id=?", (status, time.time(), task_id)
        )
        self.log("task_waiting_approval", "", task_id)
        return self.get(task_id)

    def get(self, task_id: int) -> Task | None:
        r = self.db.execute("SELECT id, title, status FROM tasks WHERE id=?", (task_id,)).fetchone()
        return self._row(r) if r else None

    def active(self) -> Task | None:
        r = self.db.execute(
            "SELECT id, title, status FROM tasks WHERE status IN ('active', 'planning', 'running', 'verifying') ORDER BY updated DESC"
        ).fetchone()
        return self._row(r) if r else None

    def list(self, status: str | None = None) -> list[Task]:
        if status:
            # Only accept valid statuses
            if status not in STATUS_CHOICES:
                return []
            rows = self.db.execute("SELECT id, title, status FROM tasks WHERE status=? ORDER BY id", (status,))
        else:
            rows = self.db.execute("SELECT id, title, status FROM tasks ORDER BY id")
        return [self._row(r) for r in rows]

    def recent(self, limit: int) -> list[Task]:
        """The last tasks, in the same order as list()."""
        rows = self.db.execute("SELECT id, title, status FROM tasks ORDER BY id DESC LIMIT ?", (limit,))
        return [self._row(r) for r in rows][::-1]

    def note_targets_since(self, note_id: int) -> list[tuple[int, int | None]]:
        """Notes are append-only. Return new note ids and their targets without loading the text."""
        return self.db.execute("SELECT id, task_id FROM notes WHERE id > ? ORDER BY id", (note_id,)).fetchall()

    def note(self, text: str, task_id: int | None = None) -> None:
        if task_id is None:
            a = self.active()
            task_id = a.id if a else None
        self.note_for(task_id, text)

    def note_for(self, task_id: int | None, text: str) -> None:
        """Save to the chosen task. An unassigned note stays unassigned."""
        self.db.execute("INSERT INTO notes (task_id, text, created) VALUES (?,?,?)", (task_id, text, time.time()))
        self.db.commit()

    def notes(self, task_id: int | None = None, limit: int = 10) -> list[str]:
        if task_id is None:
            rows = self.db.execute("SELECT text FROM notes ORDER BY id DESC LIMIT ?", (limit,))
        else:
            rows = self.db.execute("SELECT text FROM notes WHERE task_id=? ORDER BY id DESC LIMIT ?", (task_id, limit))
        return [r[0] for r in rows][::-1]

    def log(self, kind: str, text: str, task_id: int | None = None) -> None:
        self.db.execute(
            "INSERT INTO history (task_id, session, kind, text, created) VALUES (?,?,?,?,?)",
            (task_id, self.session, kind, text, time.time()),
        )
        self.db.commit()

    def summary(self) -> str:
        rows = self.db.execute("SELECT id, title, status FROM tasks WHERE status!='done' ORDER BY id")
        return "\n".join(f"#{task_id} [{status}] {title}" for task_id, title, status in rows) or "none"