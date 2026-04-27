"""Create and seed the SQLite database for the backend webdev lab."""

from __future__ import annotations

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "lab.db"


def main() -> None:
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.executescript(
        """
        DROP TABLE IF EXISTS messages;
        DROP TABLE IF EXISTS users;

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            age INTEGER NOT NULL CHECK(age >= 0)
        );

        CREATE TABLE messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message_text TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """
    )

    users = [
        ("ada", 20),
        ("grace", 21),
        ("linus", 22),
    ]
    cursor.executemany(
        "INSERT INTO users (username, age) VALUES (?, ?)",
        users,
    )

    messages = [
        (1, "Building this Flask app one route at a time."),
        (2, "SQLite plus Jinja makes backend labs much easier."),
        (3, "CRUD apps are the backbone of the modern web."),
    ]
    cursor.executemany(
        "INSERT INTO messages (user_id, message_text) VALUES (?, ?)",
        messages,
    )

    connection.commit()
    connection.close()
    print(f"Created database at {DATABASE_PATH}")


if __name__ == "__main__":
    main()
