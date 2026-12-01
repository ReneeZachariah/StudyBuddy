import sqlite3
from pathlib import Path


def get_connection():
    db_path = Path(__file__).parent / "studybuddy.db"
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def create_user_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS users(
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE
        )
    """)
    con.commit()


def add_user(con, username):
    username = username.strip()

    if not username:
        raise ValueError("Username cannot be empty")

    con.execute("""
        INSERT OR IGNORE INTO users(username)
        VALUES (?)
    """, (username,))

    con.commit()

    return get_user_id(con, username)


def get_user_id(con, username):
    cursor = con.execute("""
        SELECT user_id
        FROM users
        WHERE username = ?
    """, (username.strip(),))

    result = cursor.fetchone()

    if result is None:
        return None

    return result[0]

def get_users(con):
    cursor = con.execute("""
        SELECT * FROM users
    """)

    return [dict(row) for row in cursor.fetchall()]