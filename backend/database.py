import os
import sqlite3

# Dynamically resolve DB path to leadpilot-ai/leads.db (root of project)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "leads.db")

def init_db():
    """Initializes the database and creates the leads table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            business_id TEXT NOT NULL,
            name TEXT,
            email_or_phone TEXT,
            service_needed TEXT,
            message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()

def save_lead(business_id: str, name: str, email_or_phone: str, service_needed: str, message: str) -> int:
    """Saves a lead to the SQLite database and returns the inserted row ID."""
    # Ensure database and table are initialized
    init_db()
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO leads (business_id, name, email_or_phone, service_needed, message)
        VALUES (?, ?, ?, ?, ?)
    """, (business_id, name, email_or_phone, service_needed, message))
    
    lead_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return lead_id

def get_all_leads():
    """Helper function to fetch all leads (useful for debugging and display)."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leads ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
