import os
import sqlite3
from pathlib import Path

DB_PATH = os.getenv("CAPITOL_WATCH_DB", "data/capitol_watch.sqlite3")
COLUMNS = ["official_name","office","asset","ticker","transaction_type","transaction_date","disclosure_date","amount_min","amount_max","amount_display","owner","source_name","source_url","source_document_id","notes"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
 id INTEGER PRIMARY KEY AUTOINCREMENT, official_name TEXT NOT NULL, office TEXT NOT NULL,
 asset TEXT NOT NULL, ticker TEXT, transaction_type TEXT NOT NULL, transaction_date TEXT,
 disclosure_date TEXT, amount_min REAL, amount_max REAL, amount_display TEXT, owner TEXT,
 source_name TEXT NOT NULL, source_url TEXT NOT NULL, source_document_id TEXT, notes TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(source_name, source_document_id, official_name, asset, transaction_date, transaction_type)
);
CREATE INDEX IF NOT EXISTS idx_official ON transactions(official_name);
CREATE INDEX IF NOT EXISTS idx_ticker ON transactions(ticker);
CREATE INDEX IF NOT EXISTS idx_dates ON transactions(transaction_date, disclosure_date);
"""

def connect():
    path = Path(DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript(SCHEMA)

def insert_transaction(record):
    names = ", ".join(COLUMNS)
    marks = ", ".join("?" for _ in COLUMNS)
    with connect() as db:
        cur = db.execute(f"INSERT OR IGNORE INTO transactions ({names}) VALUES ({marks})", [record.get(k) for k in COLUMNS])
        return cur.rowcount == 1

def list_transactions(search=None, office=None, ticker=None, limit=100):
    clauses, args = [], []
    if search:
        clauses.append("(official_name LIKE ? OR asset LIKE ? OR ticker LIKE ?)")
        p = f"%{search}%"
        args.extend([p, p, p])
    if office:
        clauses.append("office LIKE ?")
        args.append(f"%{office}%")
    if ticker:
        clauses.append("ticker = ?")
        args.append(ticker.upper())
    where = "WHERE " + " AND ".join(clauses) if clauses else ""
    args.append(limit)
    with connect() as db:
        rows = db.execute(f"SELECT * FROM transactions {where} ORDER BY disclosure_date DESC, id DESC LIMIT ?", args).fetchall()
    return [dict(row) for row in rows]

def count_transactions():
    with connect() as db:
        return db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
