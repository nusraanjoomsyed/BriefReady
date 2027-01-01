"""BriefReady SQLite storage, used by the Flask backend."""
import json
import os
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = {
    "projects": ["name", "description", "json_data"],
    "analyses": ["project_id", "version"],
    "answers": ["project_id", "question_id", "question", "answer"],
    "changes": ["project_id", "information"],
    "briefs": ["project_id", "version", "source", "content"],
}
FILTERS = {"id", "project_id", "version"}


def _text(item):
    return item if isinstance(item, str) else item.get("text", "")


class Database:
    def __init__(self, path=None):
        self.path = Path(path or os.getenv("DB_PATH") or HERE / "briefready.db")
        self.lock = threading.RLock()
        with self._connect() as conn:
            conn.executescript((HERE / "schema.sql").read_text(encoding="utf-8"))

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            with conn:  # commit on success, roll back on error
                yield conn
        finally:
            conn.close()

    def _write(self, conn, table, record):
        names = ["id", *COLUMNS[table], "created_at", "data"]
        values = [record.get(n) for n in names[:-1]] + [json.dumps(record)]
        values = [json.dumps(v) if isinstance(v, (dict, list)) else v for v in values]
        updates = ", ".join(f"{n} = excluded.{n}" for n in names[1:])
        conn.execute(f"INSERT INTO {table} ({', '.join(names)}) VALUES ({', '.join('?' * len(names))}) "
                     f"ON CONFLICT(id) DO UPDATE SET {updates}", values)
        if table == "analyses":
            self._write_items(conn, record)

    def _write_items(self, conn, record):
        key = record["id"]
        current = {**record["result"], **record.get("edits", {})}
        for table in ("requirements", "questions", "deliverables", "analysis_items"):
            conn.execute(f"DELETE FROM {table} WHERE analysis_id = ?", (key,))
        for i, r in enumerate(current.get("requirements", [])):
            conn.execute("INSERT INTO requirements VALUES (?,?,?,?,?)",
                         (key, i, r["text"], r.get("status"), r.get("reason")))
        for i, q in enumerate(current.get("questions", [])):
            conn.execute("INSERT INTO questions VALUES (?,?,?,?,?)",
                         (key, i, q.get("id"), q["text"], q.get("priority")))
        for i, d in enumerate(current.get("deliverables", [])):
            done = isinstance(d, dict) and bool(d.get("done"))
            conn.execute("INSERT INTO deliverables VALUES (?,?,?,?)", (key, i, _text(d), done))
        for kind in ("vague_expressions", "unresolved_decisions", "dependencies",
                     "conflicts", "to_be_confirmed"):
            for i, item in enumerate(current.get(kind, [])):
                conn.execute("INSERT INTO analysis_items VALUES (?,?,?,?)",
                             (key, i, kind, json.dumps(item)))

    def insert(self, table, record):
        record = {**record, "id": uuid.uuid4().hex,
                  "created_at": datetime.now(timezone.utc).isoformat()}
        with self.lock, self._connect() as conn:
            self._write(conn, table, record)
        return record

    def save(self, table, record):
        """Insert or update a record whose id the caller already chose."""
        record = {"created_at": datetime.now(timezone.utc).isoformat(), **record}
        with self.lock, self._connect() as conn:
            self._write(conn, table, record)
        return record

    def delete(self, table, record_id):
        if table not in COLUMNS:
            raise ValueError("Unknown table")
        with self.lock, self._connect() as conn:  # child rows are removed by cascade
            conn.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))

    def find(self, table, **filters):
        if table not in COLUMNS or not set(filters) <= FILTERS:
            raise ValueError("Unknown table or filter")
        where = " AND ".join(f"{k} = ?" for k in filters) or "1"
        with self._connect() as conn:
            rows = conn.execute(f"SELECT data FROM {table} WHERE {where} ORDER BY created_at, rowid",
                                tuple(filters.values())).fetchall()
        return [json.loads(row[0]) for row in rows]

    def get(self, table, record_id):
        return next(iter(self.find(table, id=record_id)), None)

    def update(self, table, record_id, changes):
        with self.lock:
            record = self.get(table, record_id)
            if record:
                record.update(changes)
                with self._connect() as conn:
                    self._write(conn, table, record)
            return record
