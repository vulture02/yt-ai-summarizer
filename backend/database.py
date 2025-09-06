# database.py - Updated with ID support and delete functionality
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
    print("✅ Database initialized successfully")

def save_summary(uid, url, title, summary):
    """Save a summary to the database and return the ID"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO summaries (uid, url, title, summary) 
        VALUES (?, ?, ?, ?)
    """, (uid, url, title, summary))
    
    # Get the ID of the inserted row
    summary_id = c.lastrowid
    
    conn.commit()
    conn.close()
    
    print(f"✅ Summary saved with ID: {summary_id}")
    return summary_id

def get_summaries(uid):
    """Get all summaries for a specific user with ID"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    c.execute("""
        SELECT id, url, title, summary, created_at 
        FROM summaries 
        WHERE uid = ? 
        ORDER BY created_at DESC
    """, (uid,))
    rows = c.fetchall()
    conn.close()
    
    print(f"📚 Retrieved {len(rows)} summaries for user")
    return rows

def delete_summary(summary_id, uid):
    """Delete a specific summary (with user verification)"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    
    # First check if the summary exists and belongs to the user
    c.execute("""
        SELECT id FROM summaries 
        WHERE id = ? AND uid = ?
    """, (summary_id, uid))
    
    result = c.fetchone()
    
    if not result:
        conn.close()
        print(f"❌ Summary {summary_id} not found or access denied for user")
        return False
    
    # Delete the summary
    c.execute("""
        DELETE FROM summaries 
        WHERE id = ? AND uid = ?
    """, (summary_id, uid))
    
    deleted_count = c.rowcount
    conn.commit()
    conn.close()
    
    if deleted_count > 0:
        print(f"✅ Summary {summary_id} deleted successfully")
        return True
    else:
        print(f"❌ Failed to delete summary {summary_id}")
        return False

def get_summary_stats(uid):
    """Get summary statistics for a user"""
    conn = sqlite3.connect("summaries.db")
    c = conn.cursor()
    
    c.execute("""
        SELECT 
            COUNT(*) as total_summaries,
            MIN(created_at) as first_summary,
            MAX(created_at) as latest_summary
        FROM summaries 
        WHERE uid = ?
    """, (uid,))
    
    stats = c.fetchone()
    conn.close()
    
    return {
        'total_summaries': stats[0] if stats else 0,
        'first_summary': stats[1] if stats else None,
        'latest_summary': stats[2] if stats else None
    }