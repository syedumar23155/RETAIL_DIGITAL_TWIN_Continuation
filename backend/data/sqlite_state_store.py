"""
Durable SQLite Persistence for Operational Digital Twin States & Event Logs.

Stores mutated customer state vectors S_t = <I, M, C, J, P> and processed
omnichannel events in `datasets/processed/twin_state.db` so state survives
process restarts without lock contention against the analytical DuckDB store.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[2]
STATE_DB_PATH = ROOT / "backend" / "artifacts" / "twin_state.db"


class SQLiteStateStore:
    _instance: Optional["SQLiteStateStore"] = None
    _init_lock = threading.Lock()

    def __init__(self, db_path: Path = STATE_DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._init_schema()

    @classmethod
    def get_instance(cls) -> "SQLiteStateStore":
        if cls._instance is None:
            with cls._init_lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS twin_states (
                    visitor_id INTEGER PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS event_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT,
                    customer_id INTEGER NOT NULL,
                    provenance TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_event_log_customer ON event_log (customer_id);
                """
            )
            self._conn.commit()

    def save_twin_state(self, visitor_id: int, state_dict: Dict[str, Any]) -> None:
        payload = json.dumps(state_dict)
        now = time.time()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO twin_states (visitor_id, state_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(visitor_id) DO UPDATE SET
                    state_json = excluded.state_json,
                    updated_at = excluded.updated_at
                """,
                (int(visitor_id), payload, now),
            )
            self._conn.commit()

    def load_twin_state(self, visitor_id: int) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self._conn.execute(
                "SELECT state_json FROM twin_states WHERE visitor_id = ?",
                (int(visitor_id),),
            ).fetchone()
        if not row:
            return None
        return json.loads(row[0])

    def delete_twin_state(self, visitor_id: int) -> None:
        with self._lock:
            self._conn.execute(
                "DELETE FROM twin_states WHERE visitor_id = ?",
                (int(visitor_id),),
            )
            self._conn.commit()

    def append_event(self, payload: Dict[str, Any]) -> None:
        evt = payload.get("event", {})
        event_id = str(evt.get("eventId", ""))
        customer_id = int(evt.get("customerId", 0))
        provenance = str(evt.get("provenance", "OBSERVED"))
        raw = json.dumps(payload)
        now = time.time()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO event_log (event_id, customer_id, provenance, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (event_id, customer_id, provenance, raw, now),
            )
            self._conn.commit()

    def load_recent_events(self, limit: int = 200) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT payload_json FROM event_log ORDER BY id DESC LIMIT ?",
                (int(limit),),
            ).fetchall()
        # Return in chronological order (oldest -> newest) for deque initialization
        return [json.loads(r[0]) for r in reversed(rows)]

    def get_event_counts(self) -> Tuple[int, int, int]:
        with self._lock:
            row = self._conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN provenance = 'SYNTHETIC' THEN 1 ELSE 0 END) AS syn_cnt
                FROM event_log
                """
            ).fetchone()
        total = int(row[0] or 0)
        syn = int(row[1] or 0)
        obs = total - syn
        return total, obs, syn
