"""SQLite storage for todos."""

import os
import sqlite3
from datetime import datetime, timezone


def _get_db_path() -> str:
    return os.environ.get("TODO_DB", "todo.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(_get_db_path())
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def list_todos():
    """Return all todos, oldest first."""
    conn = _connect()
    try:
        cursor = conn.execute("SELECT id, title, done, created_at FROM todos ORDER BY created_at ASC")
        rows = cursor.fetchall()
        return [
            {"id": row[0], "title": row[1], "done": bool(row[2]), "created_at": row[3]}
            for row in rows
        ]
    finally:
        conn.close()


def list_open_todos():
    """Return only unfinished todos, oldest first."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE done = 0 ORDER BY created_at ASC"
        )
        rows = cursor.fetchall()
        return [
            {"id": row[0], "title": row[1], "done": bool(row[2]), "created_at": row[3]}
            for row in rows
        ]
    finally:
        conn.close()


def search_todos(query: str):
    """Return todos whose title contains the given text, case-insensitive."""
    if not query:
        return []
    # Escape SQL LIKE wildcards so the search is a literal substring match
    safe = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE title LIKE ? ESCAPE '\\' ORDER BY created_at ASC",
            (f"%{safe}%",),
        )
        rows = cursor.fetchall()
        return [
            {"id": row[0], "title": row[1], "done": bool(row[2]), "created_at": row[3]}
            for row in rows
        ]
    finally:
        conn.close()


def get_oldest_open_todo() -> dict:
    """Return the oldest open (undone) todo, or raise ValueError if none."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE done = 0 ORDER BY created_at ASC, id ASC LIMIT 1"
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError("No open todos found")
        return {
            "id": row[0],
            "title": row[1],
            "done": bool(row[2]),
            "created_at": row[3],
        }
    finally:
        conn.close()


def get_count() -> int:
    """Return the total number of todos."""
    conn = _connect()
    try:
        cursor = conn.execute("SELECT COUNT(*) FROM todos")
        row = cursor.fetchone()
        return row[0]
    finally:
        conn.close()


def get_completed_count() -> int:
    """Return the number of completed todos."""
    conn = _connect()
    try:
        cursor = conn.execute("SELECT COUNT(*) FROM todos WHERE done = 1")
        row = cursor.fetchone()
        return row[0] if row[0] is not None else 0
    finally:
        conn.close()


def get_completed_ids() -> list[int]:
    """Return the IDs of all completed todos, ordered by creation time."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id FROM todos WHERE done = 1 ORDER BY created_at ASC"
        )
        return [row[0] for row in cursor.fetchall()]
    finally:
        conn.close()


def get_stats() -> dict:
    """Return total, done, and open counts."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT COUNT(*), SUM(done), COUNT(*) - SUM(done) FROM todos"
        )
        row = cursor.fetchone()
        return {
            "total": row[0],
            "done": row[1] if row[1] is not None else 0,
            "open": row[2] if row[2] is not None else 0,
        }
    finally:
        conn.close()


def create_todo(title: str) -> dict:
    """Insert a new todo and return it."""
    now = datetime.now(timezone.utc).isoformat()
    conn = _connect()
    try:
        cursor = conn.execute(
            "INSERT INTO todos (title, done, created_at) VALUES (?, 0, ?)",
            (title, now),
        )
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "title": title,
            "done": False,
            "created_at": now,
        }
    finally:
        conn.close()


def update_todo(id: int, done: bool) -> dict:
    """Update the done flag of a todo. Returns the updated todo, or raises ValueError if not found."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE id = ?",
            (id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError(f"Todo with id {id} not found")
        conn.execute("UPDATE todos SET done = ? WHERE id = ?", (int(done), id))
        conn.commit()
        return {
            "id": row[0],
            "title": row[1],
            "done": bool(done),
            "created_at": row[3],
        }
    finally:
        conn.close()


def toggle_todo(id: int) -> dict:
    """Flip the done flag of a todo. Returns the updated todo, or raises ValueError if not found."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE id = ?",
            (id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError(f"Todo with id {id} not found")
        new_done = 1 if row[2] == 0 else 0
        conn.execute("UPDATE todos SET done = ? WHERE id = ?", (new_done, id))
        conn.commit()
        return {
            "id": row[0],
            "title": row[1],
            "done": new_done == 1,
            "created_at": row[3],
        }
    finally:
        conn.close()


def duplicate_todo(id: int) -> dict:
    """Duplicate a todo by id. Returns the newly created todo, or raises ValueError if not found."""
    conn = _connect()
    try:
        cursor = conn.execute(
            "SELECT id, title, done, created_at FROM todos WHERE id = ?",
            (id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError(f"Todo with id {id} not found")
        title = f"{row[1]} (copy)"
        now = datetime.now(timezone.utc).isoformat()
        cursor = conn.execute(
            "INSERT INTO todos (title, done, created_at) VALUES (?, 0, ?)",
            (title, now),
        )
        conn.commit()
        return {
            "id": cursor.lastrowid,
            "title": title,
            "done": False,
            "created_at": now,
        }
    finally:
        conn.close()


def delete_todo(id: int) -> None:
    """Delete a todo by id. Raises ValueError if not found."""
    conn = _connect()
    try:
        cursor = conn.execute("DELETE FROM todos WHERE id = ?", (id,))
        conn.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Todo with id {id} not found")
    finally:
        conn.close()


def delete_completed_todos() -> int:
    """Delete all completed todos. Returns the number deleted."""
    conn = _connect()
    try:
        cursor = conn.execute("DELETE FROM todos WHERE done = 1")
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()
