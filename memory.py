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
    id INTERGER PRIMARY KEY AUTOINCREMENT,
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

