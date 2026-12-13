"""SQLite persistence with UTC timestamps and foreign keys."""
import sqlite3, json
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS episodes(id TEXT PRIMARY KEY, pair_id TEXT, scenario TEXT NOT NULL, workload TEXT NOT NULL, seed INTEGER NOT NULL, mode TEXT NOT NULL, status TEXT NOT NULL, manifest_json TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS observation_samples(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    episode_id TEXT NOT NULL,
    collected_at TEXT NOT NULL,
    source TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(episode_id) REFERENCES episodes(id)
);
CREATE INDEX IF NOT EXISTS idx_observation_samples_episode_time
ON observation_samples(episode_id, collected_at);

CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY, episode_id TEXT, failure_type TEXT, probability REAL, lead_time_seconds REAL, features_json TEXT, created_at TEXT NOT NULL, FOREIGN KEY(episode_id) REFERENCES episodes(id));
CREATE TABLE IF NOT EXISTS snapshots(id TEXT PRIMARY KEY, target TEXT NOT NULL, payload_json TEXT NOT NULL, sha256 TEXT NOT NULL, valid INTEGER NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS actions(id TEXT PRIMARY KEY, episode_id TEXT, target TEXT NOT NULL, failure_type TEXT, action_type TEXT NOT NULL, status TEXT NOT NULL, idempotency_key TEXT UNIQUE NOT NULL, snapshot_id TEXT, details_json TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(episode_id) REFERENCES episodes(id), FOREIGN KEY(snapshot_id) REFERENCES snapshots(id));
CREATE TABLE IF NOT EXISTS estimates(id INTEGER PRIMARY KEY, action_id TEXT NOT NULL, method TEXT NOT NULL, output_json TEXT NOT NULL, FOREIGN KEY(action_id) REFERENCES actions(id));
CREATE TABLE IF NOT EXISTS evaluations(id INTEGER PRIMARY KEY, action_id TEXT NOT NULL, verdict TEXT NOT NULL, slo_before REAL, slo_after REAL, explanation TEXT NOT NULL, evidence_json TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(action_id) REFERENCES actions(id));
CREATE TABLE IF NOT EXISTS rollbacks(id INTEGER PRIMARY KEY, action_id TEXT NOT NULL, status TEXT NOT NULL, details_json TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(action_id) REFERENCES actions(id));
CREATE TABLE IF NOT EXISTS bandit(failure_type TEXT NOT NULL, action_type TEXT NOT NULL, q REAL NOT NULL DEFAULT 0, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(failure_type, action_type));
CREATE TABLE IF NOT EXISTS prediction_events(
    id INTEGER PRIMARY KEY,
    episode_id TEXT NOT NULL,
    failure_type TEXT NOT NULL,
    predicted INTEGER NOT NULL CHECK(predicted IN (0, 1)),
    predicted_at TEXT NOT NULL,
    source TEXT NOT NULL,
    evidence_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(episode_id, failure_type),
    FOREIGN KEY(episode_id) REFERENCES episodes(id)
);
CREATE TABLE IF NOT EXISTS observed_outcomes(
    id INTEGER PRIMARY KEY,
    episode_id TEXT NOT NULL,
    failure_type TEXT NOT NULL,
    occurred INTEGER NOT NULL CHECK(occurred IN (0, 1)),
    observed_at TEXT NOT NULL,
    source TEXT NOT NULL,
    evidence_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(episode_id, failure_type),
    FOREIGN KEY(episode_id) REFERENCES episodes(id)
);

CREATE TABLE IF NOT EXISTS controller_events(id INTEGER PRIMARY KEY, level TEXT NOT NULL, message TEXT NOT NULL, details_json TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_actions_target_time ON actions(target, created_at);
CREATE INDEX IF NOT EXISTS idx_episodes_pair ON episodes(pair_id);
"""

def utcnow(): return datetime.now(timezone.utc).isoformat()

class Database:
    def __init__(self, path="data/recovery.db"):
        self.path=path; Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as con: con.executescript(SCHEMA)
    def connect(self):
        con=sqlite3.connect(self.path, timeout=15); con.row_factory=sqlite3.Row; con.execute("PRAGMA foreign_keys=ON"); return con
    @contextmanager
    def transaction(self):
        con=self.connect()
        try:
            con.execute("BEGIN IMMEDIATE"); yield con; con.commit()
        except Exception: con.rollback(); raise
        finally: con.close()
    def event(self, level, message, details=None):
        with self.transaction() as c: c.execute("INSERT INTO controller_events(level,message,details_json,created_at) VALUES(?,?,?,?)",(level,message,json.dumps(details or {}),utcnow()))
