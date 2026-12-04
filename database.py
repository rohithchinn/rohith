import sqlite3
from datetime import datetime
import os
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "visitors.db")


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    try:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pass_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            purpose TEXT NOT NULL,
            person_to_meet TEXT NOT NULL,
            entry_time TEXT,
            exit_time TEXT,
            status TEXT DEFAULT 'Pending'
        )
        """)
        admin = conn.execute(
            "SELECT id, password FROM admins WHERE username = ?", ("admin",)
        ).fetchone()
        if not admin:
            conn.execute(
                "INSERT INTO admins (username, password) VALUES (?, ?)",
                ("admin", generate_password_hash("admin123"))
            )
        elif not str(admin["password"]).startswith(("scrypt:", "pbkdf2:", "argon2:")):
            conn.execute(
                "UPDATE admins SET password=? WHERE username=?",
                (generate_password_hash("admin123" if admin["password"] == "admin123"
                                       else admin["password"]), "admin")
            )
        conn.commit()
    finally:
        conn.close()


def get_all_visitors():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM visitors ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def get_visitor(pass_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM visitors WHERE pass_id = ?", (pass_id,)
    ).fetchone()
    conn.close()
    return row


def current_time():
    return datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
