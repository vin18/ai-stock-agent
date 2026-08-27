import sqlite3
from datetime import datetime


DB_PATH = "memory.db"

ALLOWED_MEMORY_KEYS = {
    "preferred_market",
    "preferred_currency",
    "favorite_stocks",
    "preferred_sector",
}


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_memory():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                category TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        existing_columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(memories)")
        }

        if "category" not in existing_columns:
            conn.execute(
                "ALTER TABLE memories ADD COLUMN category TEXT NOT NULL DEFAULT 'preference'"
            )

        if "created_at" not in existing_columns:
            conn.execute(
                "ALTER TABLE memories ADD COLUMN created_at TEXT NOT NULL DEFAULT ''"
            )

        if "updated_at" not in existing_columns:
            conn.execute(
                "ALTER TABLE memories ADD COLUMN updated_at TEXT NOT NULL DEFAULT ''"
            )

        conn.commit()


def set_memory(
    key: str,
    value: str,
    category: str = "preference"
):

    if key not in ALLOWED_MEMORY_KEYS:
        raise ValueError(
            f"Memory key is not allowed: {key}"
        )

    if category != "preference":
        raise ValueError(
            "Only preference memories can be persisted."
        )

    now = datetime.utcnow().isoformat()

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO memories (
                key,
                value,
                category,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(key)
            DO UPDATE SET
                value = excluded.value,
                category = excluded.category,
                updated_at = excluded.updated_at
        """, (
            key,
            value,
            category,
            now,
            now
        ))

        conn.commit()


def get_memory(key: str):

    with get_connection() as conn:

        row = conn.execute("""
            SELECT value
            FROM memories
            WHERE key = ?
        """, (key,)).fetchone()

    if row is None:
        return None

    return row[0]


def get_memories_by_category(category: str):

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT key, value
            FROM memories
            WHERE category = ?
            ORDER BY updated_at DESC
        """, (category,)).fetchall()

    return dict(rows)


def delete_memory(key: str):

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM memories
            WHERE key = ?
        """, (key,))

        conn.commit()


def list_memories():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT key, value, category
            FROM memories
            ORDER BY updated_at DESC
        """).fetchall()

    return rows