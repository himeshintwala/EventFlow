import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
 password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('USER','ADMIN'))
);
CREATE TABLE IF NOT EXISTS events (
 id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
 venue TEXT NOT NULL, category TEXT NOT NULL, starts_at TEXT NOT NULL,
 price_paise INTEGER NOT NULL CHECK(price_paise >= 0),
 seats_available INTEGER NOT NULL CHECK(seats_available >= 0), archived INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS bookings (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 event_id INTEGER NOT NULL REFERENCES events(id), tickets INTEGER NOT NULL CHECK(tickets > 0),
 price_paise INTEGER NOT NULL, total_paise INTEGER NOT NULL, booked_at TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('confirmed','cancelled'))
);
CREATE INDEX IF NOT EXISTS bookings_user ON bookings(user_id);
CREATE INDEX IF NOT EXISTS events_start ON events(starts_at);
'''


def connect(path):
    db = sqlite3.connect(path, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db


def initialize(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with connection(path) as db:
        db.execute('PRAGMA journal_mode = WAL')
        db.executescript(SCHEMA)


@contextmanager
def connection(path, write=False):
    """Reserve the SQLite writer before reading inventory and roll back failed writes."""
    db = connect(path)
    try:
        if write:
            db.execute('BEGIN IMMEDIATE')
        yield db
        if write:
            db.commit()
    except BaseException:
        if write:
            db.rollback()
        raise
    finally:
        db.close()
