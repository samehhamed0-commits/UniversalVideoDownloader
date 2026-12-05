import sqlite3
from datetime import datetime, timezone
from app.config import DB_FILE

def connect():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_FILE)
    con.execute("""
        CREATE TABLE IF NOT EXISTS downloads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            filepath TEXT,
            quality TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    return con

def add_record(title, url, filepath, quality, status):
    with connect() as con:
        cur = con.execute(
            "INSERT INTO downloads(title,url,filepath,quality,status,created_at) VALUES(?,?,?,?,?,?)",
            (title, url, filepath, quality, status, datetime.now(timezone.utc).isoformat())
        )
        return cur.lastrowid

def update_record(record_id, status, filepath=None):
    with connect() as con:
        con.execute("UPDATE downloads SET status=?, filepath=COALESCE(?,filepath) WHERE id=?",
                    (status, filepath, record_id))

def get_records():
    with connect() as con:
        return con.execute(
            "SELECT id,title,url,filepath,quality,status,created_at FROM downloads ORDER BY id DESC"
        ).fetchall()

def delete_record(record_id):
    with connect() as con:
        con.execute("DELETE FROM downloads WHERE id=?", (record_id,))

def clear_records():
    with connect() as con:
        con.execute("DELETE FROM downloads")
