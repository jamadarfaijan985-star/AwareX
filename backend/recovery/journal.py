import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "recovery" / "awarex_recovery.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_journal():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS operation_journal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operation_id TEXT UNIQUE NOT NULL,
            module TEXT NOT NULL,
            action TEXT NOT NULL,
            collection TEXT NOT NULL,
            document_id TEXT NOT NULL,
            payload TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING'
        )
    """)

    conn.commit()
    conn.close()


def record_operation(
    operation_id,
    module,
    action,
    collection,
    document_id,
    payload
):
    conn = get_connection()

    conn.execute("""
        INSERT OR REPLACE INTO operation_journal
        (
            operation_id,
            module,
            action,
            collection,
            document_id,
            payload,
            timestamp,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        operation_id,
        module,
        action,
        collection,
        document_id,
        json.dumps(payload),
        datetime.now(timezone.utc).isoformat(),
        "PENDING"
    ))

    conn.commit()
    conn.close()


def mark_synced(operation_id):
    conn = get_connection()

    conn.execute("""
        UPDATE operation_journal
        SET status = 'SYNCED'
        WHERE operation_id = ?
    """, (operation_id,))

    conn.commit()
    conn.close()


def get_pending_operations():
    conn = get_connection()

    rows = conn.execute("""
        SELECT
            operation_id,
            module,
            action,
            collection,
            document_id,
            payload,
            timestamp
        FROM operation_journal
        WHERE status = 'PENDING'
        ORDER BY id ASC
    """).fetchall()

    conn.close()

    operations = []

    for row in rows:
        operations.append({
            "operation_id": row[0],
            "module": row[1],
            "action": row[2],
            "collection": row[3],
            "document_id": row[4],
            "payload": json.loads(row[5]),
            "timestamp": row[6]
        })

    return operations


initialize_journal()
