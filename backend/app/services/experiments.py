"""SQLite storage for the research notebook.

Entries are partitioned by a random "workspace key" generated in each browser. Only a hash
of the key is stored. This keeps visitors of a public deployment from seeing each other's
notes; it is not a user-account system.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from app.core.errors import QuantumError

MAX_PER_WORKSPACE = 500
MAX_TOTAL = 20_000


class ExperimentStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db, db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS experiments (
                    id TEXT PRIMARY KEY, workspace TEXT NOT NULL, title TEXT NOT NULL,
                    category TEXT NOT NULL, notes TEXT NOT NULL, data TEXT NOT NULL,
                    created_at TEXT NOT NULL)"""
            )
            db.execute("CREATE INDEX IF NOT EXISTS idx_workspace ON experiments(workspace, created_at)")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    @staticmethod
    def _hash(key: str) -> str:
        return hashlib.sha256(key.encode()).hexdigest()

    @staticmethod
    def _record(row: sqlite3.Row) -> dict:
        return {k: (json.loads(row[k]) if k == "data" else row[k])
                for k in ("id", "title", "category", "notes", "data", "created_at")}

    def create(self, key: str, title: str, category: str, notes: str, data: dict) -> dict:
        workspace = self._hash(key)
        record = {
            "id": uuid.uuid4().hex, "title": title, "category": category, "notes": notes,
            "data": data, "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with closing(self._connect()) as db, db:
            total = db.execute("SELECT COUNT(*) FROM experiments").fetchone()[0]
            mine = db.execute("SELECT COUNT(*) FROM experiments WHERE workspace = ?", (workspace,)).fetchone()[0]
            if mine >= MAX_PER_WORKSPACE or total >= MAX_TOTAL:
                raise QuantumError("The notebook is full; delete some entries first")
            db.execute(
                "INSERT INTO experiments VALUES (?, ?, ?, ?, ?, ?, ?)",
                (record["id"], workspace, title, category, notes, json.dumps(data), record["created_at"]),
            )
        return record

    def list(self, key: str) -> list[dict]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT * FROM experiments WHERE workspace = ? ORDER BY created_at DESC", (self._hash(key),)
            ).fetchall()
        return [self._record(r) for r in rows]

    def delete(self, key: str, experiment_id: str) -> bool:
        with closing(self._connect()) as db, db:
            cursor = db.execute(
                "DELETE FROM experiments WHERE id = ? AND workspace = ?", (experiment_id, self._hash(key))
            )
        return cursor.rowcount > 0


def _safe_cell(value: str) -> str:
    """Stop spreadsheet programs from treating user text as a formula."""
    return f"'{value}" if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def to_csv(records: list[dict]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "created_at", "title", "category", "notes", "data_json"])
    for r in records:
        writer.writerow([r["id"], r["created_at"], _safe_cell(r["title"]), _safe_cell(r["category"]),
                         _safe_cell(r["notes"]), json.dumps(r["data"])])
    return buffer.getvalue()
