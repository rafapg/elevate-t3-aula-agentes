"""Estado, deduplicação e idempotência num SQLite local. Em produção: Postgres."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from core import RunState

SCHEMA = """
CREATE TABLE IF NOT EXISTS processed_events (key TEXT PRIMARY KEY, run_id TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, state TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS issues (key TEXT PRIMARY KEY, ref TEXT NOT NULL);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SqliteStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        with self._db() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _db(self):
        conn = sqlite3.connect(self.path)
        try:
            with conn:  # commit no sucesso, rollback no erro
                yield conn
        finally:
            conn.close()

    # ---------- deduplicação do gatilho ----------

    def claim_event(self, key: str, run_id: str) -> str | None:
        """Registra o evento. Devolve None se é novo, ou o run_id que já o processou."""
        with self._db() as db:
            inserted = db.execute("INSERT OR IGNORE INTO processed_events VALUES (?, ?, ?)",
                                  (key, run_id, _now())).rowcount
            if inserted:
                return None
            return db.execute("SELECT run_id FROM processed_events WHERE key = ?", (key,)).fetchone()[0]

    # ---------- StateStore ----------

    def save(self, run: RunState) -> None:
        with self._db() as db:
            db.execute("INSERT OR REPLACE INTO runs VALUES (?, ?, ?)", (run.run_id, run.model_dump_json(), _now()))

    def load(self, run_id: str) -> RunState:
        with self._db() as db:
            row = db.execute("SELECT state FROM runs WHERE run_id = ?", (run_id,)).fetchone()
        if row is None:
            raise KeyError(f"run '{run_id}' não encontrada em {self.path.name}")
        return RunState.model_validate_json(row[0])

    # ---------- idempotência de open_issue ----------

    def issue_ref(self, key: str) -> str | None:
        with self._db() as db:
            row = db.execute("SELECT ref FROM issues WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def remember_issue(self, key: str, ref: str) -> None:
        with self._db() as db:
            db.execute("INSERT INTO issues VALUES (?, ?)", (key, ref))
