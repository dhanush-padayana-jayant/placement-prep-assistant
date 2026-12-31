"""SQLite storage: users, questions and attempts."""
import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import contextmanager

from questions_data import QUESTIONS

DB_PATH = os.environ.get("PREP_DB", os.path.join(os.path.dirname(__file__), "prep.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    salt TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    question TEXT NOT NULL UNIQUE,
    model_answer TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    question_id INTEGER NOT NULL REFERENCES questions(id),
    answer TEXT NOT NULL,
    score REAL NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id);
"""

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
MIN_PASSWORD = 6
PBKDF2_ROUNDS = 200_000


@contextmanager
def connect(path=None):
    conn = sqlite3.connect(path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(path=None):
    """Create tables and load the question bank (new questions only)."""
    with connect(path) as conn:
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT OR IGNORE INTO questions (topic, difficulty, question, model_answer) "
            "VALUES (?, ?, ?, ?)",
            QUESTIONS,
        )


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), PBKDF2_ROUNDS).hex()


def create_user(username, password, path=None):
    """Return (ok, message)."""
    username = username.strip()
    if not USERNAME_RE.match(username):
        return False, "Username must be 3-30 characters: letters, numbers, _ . -"
    if len(password) < MIN_PASSWORD:
        return False, f"Password must be at least {MIN_PASSWORD} characters."
    salt = os.urandom(16).hex()
    try:
        with connect(path) as conn:
            conn.execute(
                "INSERT INTO users (username, salt, password_hash) VALUES (?, ?, ?)",
                (username, salt, _hash(password, salt)),
            )
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Account created."


def check_login(username, password, path=None):
    """Return the user id if the credentials are right, otherwise None."""
    with connect(path) as conn:
        row = conn.execute(
            "SELECT id, salt, password_hash FROM users WHERE username = ?", (username.strip(),)
        ).fetchone()
    if row is None:
        # Do the same work anyway so response time does not reveal valid usernames.
        _hash(password, "00" * 16)
        return None
    if hmac.compare_digest(_hash(password, row["salt"]), row["password_hash"]):
        return row["id"]
    return None


def topics(path=None):
    with connect(path) as conn:
        return [r["topic"] for r in conn.execute("SELECT DISTINCT topic FROM questions ORDER BY topic")]


def get_questions(topic=None, difficulty=None, path=None):
    sql, args = "SELECT * FROM questions WHERE 1=1", []
    if topic and topic != "All":
        sql += " AND topic = ?"
        args.append(topic)
    if difficulty and difficulty != "All":
        sql += " AND difficulty = ?"
        args.append(difficulty)
    with connect(path) as conn:
        return [dict(r) for r in conn.execute(sql + " ORDER BY id", args)]


def all_model_answers(path=None):
    with connect(path) as conn:
        return [r["model_answer"] for r in conn.execute("SELECT model_answer FROM questions")]


def save_attempt(user_id, question_id, answer, score, path=None):
    with connect(path) as conn:
        conn.execute(
            "INSERT INTO attempts (user_id, question_id, answer, score) VALUES (?, ?, ?, ?)",
            (user_id, question_id, answer, score),
        )


def recent_attempts(user_id, limit=10, path=None):
    with connect(path) as conn:
        rows = conn.execute(
            "SELECT q.topic, q.question, a.score, a.created_at FROM attempts a "
            "JOIN questions q ON q.id = a.question_id WHERE a.user_id = ? "
            "ORDER BY a.id DESC LIMIT ?",
            (user_id, limit),
        )
        return [dict(r) for r in rows]
