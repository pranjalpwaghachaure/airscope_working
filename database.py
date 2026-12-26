"""SQLite persistence layer for AirScope Pro."""
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "airscope.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS air_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            payload TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS app_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            record_id INTEGER,
            details TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%S','now','localtime'))
        )""")


def get_records():
    initialize()
    with _connect() as conn:
        rows = conn.execute("SELECT id, payload FROM air_records ORDER BY id").fetchall()
        meta = conn.execute("SELECT value FROM app_metadata WHERE key='source'").fetchone()
    records = []
    for row in rows:
        item = json.loads(row["payload"])
        item["_id"] = row["id"]
        records.append(item)
    return records, (meta["value"] if meta else "SQLite database")


def replace_records(records, source="CSV"):
    initialize()
    with _connect() as conn:
        conn.execute("DELETE FROM air_records")
        conn.executemany("INSERT INTO air_records(payload) VALUES (?)",
                         [(json.dumps(r, allow_nan=False, default=str),) for r in records])
        conn.execute("INSERT INTO app_metadata(key,value) VALUES('source', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (str(source),))


def add_record(record):
    initialize()
    clean = {k: v for k, v in record.items() if k != "_id"}
    with _connect() as conn:
        cur = conn.execute("INSERT INTO air_records(payload) VALUES (?)", (json.dumps(clean, allow_nan=False, default=str),))
        return cur.lastrowid


def update_record(record_id, record):
    initialize()
    clean = {k: v for k, v in record.items() if k != "_id"}
    with _connect() as conn:
        cur = conn.execute("UPDATE air_records SET payload=? WHERE id=?", (json.dumps(clean, allow_nan=False, default=str), int(record_id)))
        return cur.rowcount > 0


def delete_record(record_id):
    initialize()
    with _connect() as conn:
        cur = conn.execute("DELETE FROM air_records WHERE id=?", (int(record_id),))
        return cur.rowcount > 0


def log_activity(action, record_id=None, details=""):
    """Persist a user-visible audit entry in SQLite."""
    initialize()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO activity_log(action, record_id, details) VALUES (?, ?, ?)",
            (str(action), record_id, str(details))
        )


def get_activity(limit=100):
    initialize()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, action, record_id, details, created_at FROM activity_log ORDER BY id DESC LIMIT ?",
            (int(limit),)
        ).fetchall()
    return [dict(row) for row in rows]
