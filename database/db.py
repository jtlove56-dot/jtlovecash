"""
Database initialization and schema for Jt Love Cash.
Uses SQLite — no external DB required.
"""

import sqlite3
import os


def get_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str):
    """Create all tables if they don't exist."""
    os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else ".", exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
        PRAGMA journal_mode=WAL;

        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    UNIQUE NOT NULL,
            email       TEXT    UNIQUE NOT NULL,
            password_hash TEXT  NOT NULL,
            full_name   TEXT    NOT NULL,
            balance     REAL    DEFAULT 1000.00,
            avatar_initials TEXT,
            created_at  TEXT    DEFAULT (datetime('now')),
            updated_at  TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS cards (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL REFERENCES users(id),
            card_number     TEXT    NOT NULL,
            cardholder_name TEXT    NOT NULL,
            expiry_month    TEXT    NOT NULL,
            expiry_year     TEXT    NOT NULL,
            cvv             TEXT    NOT NULL,
            card_image_path TEXT,
            created_at      TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id       INTEGER REFERENCES users(id),
            receiver_id     INTEGER REFERENCES users(id),
            amount          REAL    NOT NULL,
            note            TEXT    DEFAULT '',
            transaction_type TEXT   NOT NULL,
            status          TEXT    DEFAULT 'completed',
            reference_id    TEXT    UNIQUE NOT NULL,
            created_at      TEXT    DEFAULT (datetime('now'))
        );
    """)

    conn.commit()
    conn.close()
    print(f"[DB] Database initialized at: {db_path}")
