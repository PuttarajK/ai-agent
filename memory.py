# Database code: sessions, messages, notes and facts (SQLite)

import sqlite3
from datetime import datetime
from pathlib import Path

from google.genai import types # used from Day 16

DB_PATH = Path(__file__).parent / "agent.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions (id)
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

def _connect():
    """Open the database. Tables are created if they don't exist yet."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn

def _now():
    return datetime.now().strftime("%Y-%m-%D %H:%M:%S")

def create_session(title = "New Chat"):
    """Start a new chat and return its id."""
    conn = _connect()
    cursor = conn.execute(
        "INSERT INTO sessions (title, created_at) VALUES (?, ?)", (title, _now())
    )
    conn.commit()
    session_id = cursor.lastrowid
    conn.close()
    return session_id

def list_sessions():
    """All chats, newest first, as a list of dictionaries."""
    conn = _connect()
    rows = conn.execute(
        "SELECT id, title, created_at FROM sessions ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]

def rename_session(session_id, title):
    """Charge a chat's title."""
    conn = _connect()
    conn.execute("UPDATE sessions SET title = ? WHERE id = ?", (title, session_id))
    conn.commit()
    conn.close()

def save_message(session_id, content):
    """Save one message (a types.Content object) to the database."""
    conn = _connect()
    conn.execute(
        "INSERT INTO messages (session_id, role, content_json, created_at)"
        "VALUES (?, ?, ?, ?)",
        (
            session_id,
            content.role or "model",
            content.model_dump_json(exclude_none = True),
            _now(),
        ),
    )
    conn.commit()
    conn.close()

def load_messages(session_id, limit=None):
    """Load a chat's messages in order. With limit, load only the latest ones."""
    conn = _connect()
    if limit:
        rows = conn.execute(
            "SELECT content_json FROM messages WHERE session_id = ?"
            "ORDER BY id DESC LIMIT ?",
            (session_id, limit),
        ).fetchall()
        rows.reverse()
    else:
        rows = conn.execute(
            "SELECT content_json FROM messages WHERE session_id = ? ORDER BY id",
            (session_id,),
        ).fetchall()
    conn.close()
    return [types.Content.model_validate_json(row["content_json"]) for row in rows]

def add_note(text):
    """Save a note."""
    conn = _connect()
    conn.execute("INSERT INTO notes (text, created_at) VALUES (?, ?)", (text, _now()))
    conn.commit()
    conn.close()

def list_notes(limit=20):
    """The newest notes first."""
    conn = _connect()
    rows = conn.execute(
        "SELECT id, text, created_at FROM notes ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_fact(text):
    """Save a lasting fact. Duplicates are ignored."""
    conn = _connect()
    exists = conn.execute("SELECT 1 FROM facts WHERE text = ?", (text,)).fetchone()
    if not exists:
        conn.execute("INSERT INTO facts (text, created_at) VALUES (?, ?)", (text, _now()))
        conn.commit()
    conn.close()

def list_facts(limit=20):
    """Thw newest facts, as alist of text."""
    conn = _connect()
    rows = conn.execute(
        "SELECT text FROM facts ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [row["text"] for row in rows]