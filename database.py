
import sqlite3

DB_NAME = "monitor.db"


# Create database tables
def create_table():

    conn = sqlite3.connect(DB_NAME)

    # Store API monitoring history
    conn.execute("""
        CREATE TABLE IF NOT EXISTS api_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            url TEXT,
            checked_at TEXT,
            status_code INTEGER,
            response_ms REAL,
            outcome TEXT,
            error TEXT
        )
    """)

    # Store dynamically registered APIs
    conn.execute("""
        CREATE TABLE IF NOT EXISTS registered_apis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# Save API monitoring result
def save_result(result):

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO api_history (
            name,
            url,
            checked_at,
            status_code,
            response_ms,
            outcome,
            error
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        result["name"],
        result["url"],
        result["checked_at"],
        result["status_code"],
        result["response_ms"],
        result["outcome"],
        result["error"]
    ))

    conn.commit()
    conn.close()


# Retrieve monitoring history
def get_history():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.execute("""
        SELECT
            id,
            name,
            url,
            checked_at,
            status_code,
            response_ms,
            outcome,
            error
        FROM api_history
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows


# Register a new API
def register_api(name, url, created_at):

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO registered_apis (name, url, created_at)
        VALUES (?, ?, ?)
    """, (name, url, created_at))

    conn.commit()
    conn.close()


# Retrieve all registered APIs
def get_registered_apis():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.execute("""
        SELECT id, name, url, created_at
        FROM registered_apis
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows
