import sqlite3
from datetime import datetime

def init_db():
    """Initialize SQLite database with summaries table"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid TEXT NOT NULL,
            url TEXT NOT NULL,
            title TEXT,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_summary(uid, url, title, summary):
    """Save a summary to the database"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO summaries (uid, url, title, summary) 
        VALUES (?, ?, ?, ?)
    """, (uid, url, title, summary))
    conn.commit()
    conn.close()

def get_summaries(uid):
    """Get all summaries for a specific user"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    c.execute("""
        SELECT url, title, summary, created_at 
        FROM summaries 
        WHERE uid = ? 
        ORDER BY created_at DESC
    """, (uid,))
    rows = c.fetchall()
    conn.close()
    return rows