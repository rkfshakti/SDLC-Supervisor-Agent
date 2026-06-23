"""Small SQL injection prevention demo.

This file is intentionally safe and suitable for demo/training use.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("demo_users.db")


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                role TEXT NOT NULL
            )
            """
        )
        cur.execute("INSERT OR IGNORE INTO users (username, role) VALUES (?, ?)", ("alice", "admin"))
        cur.execute("INSERT OR IGNORE INTO users (username, role) VALUES (?, ?)", ("bob", "user"))
        conn.commit()
    finally:
        conn.close()


def find_user_safe(username: str) -> list[tuple[int, str, str]]:
    """Safe query using placeholders (prevents SQL injection)."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, username, role FROM users WHERE username = ?", (username,))
        return cur.fetchall()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()

    user_input = input("Enter username: ").strip()
    rows = find_user_safe(user_input)

    if rows:
        print("Matched rows:")
        for row in rows:
            print(row)
    else:
        print("No user found")
