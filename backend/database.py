
import sqlite3
import json
from uuid import uuid4
from contextlib import contextmanager

from backend.config import DATABASE_PATH


@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata TEXT DEFAULT '{}',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );
        """)


def create_conversation(title="New Chat"):
    conversation_id = str(uuid4())

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO conversations (id, title) VALUES (?, ?)",
            (conversation_id, title)
        )

    return conversation_id


def save_message(conversation_id, role, content, metadata=None):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO messages
            (conversation_id, role, content, metadata)
            VALUES (?, ?, ?, ?)
        """, (
            conversation_id,
            role,
            content,
            json.dumps(metadata or {})
        ))


def get_history(conversation_id, limit=6):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT role, content, metadata
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (conversation_id, limit)).fetchall()

    return [
        {
            "role": row["role"],
            "content": row["content"],
            **json.loads(row["metadata"])
        }
        for row in reversed(rows)
    ]


def list_conversations():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM conversations
            ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


def conversation_exists(conversation_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,)
        ).fetchone()

    return row is not None


def delete_conversation(conversation_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM conversations WHERE id = ?",
            (conversation_id,)
        )
