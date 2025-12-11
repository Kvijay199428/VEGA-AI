"""
SQLite Database Setup and Utilities
Creates and manages the vegaAIagent.db database
"""

import sqlite3
import os
from pathlib import Path
from datetime import datetime
import json

# Database path
DB_DIR = Path(__file__).parent / "DB"
DB_PATH = DB_DIR / "vegaAIagent.db"

def init_database():
    """Initialize the SQLite database with all required tables"""
    # Create DB directory if it doesn't exist
    DB_DIR.mkdir(exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # OpenRouter API Keys table - supports multiple keys
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS openrouter_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL DEFAULT 'default',
            api_key TEXT NOT NULL,
            key_name TEXT,
            is_active BOOLEAN NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    
    # Check if we need to add new columns to existing table
    cursor.execute("PRAGMA table_info(openrouter_settings)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'is_active' not in columns:
        cursor.execute("ALTER TABLE openrouter_settings ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 0")
    
    if 'key_name' not in columns:
        cursor.execute("ALTER TABLE openrouter_settings ADD COLUMN key_name TEXT")
    
    # Remove UNIQUE constraint if it exists (for multiple keys support)
    # We'll handle this by recreating the table if needed
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='openrouter_settings'")
    result = cursor.fetchone()
    if result and 'UNIQUE(user_id)' in result[0]:
        # Backup existing data
        cursor.execute("SELECT * FROM openrouter_settings")
        existing_data = cursor.fetchall()
        
        # Drop and recreate table
        cursor.execute("DROP TABLE openrouter_settings")
        cursor.execute("""
            CREATE TABLE openrouter_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL DEFAULT 'default',
                api_key TEXT NOT NULL,
                key_name TEXT,
                is_active BOOLEAN NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Restore data and set first key as active
        if existing_data:
            for i, row in enumerate(existing_data):
                is_active = 1 if i == 0 else 0
                cursor.execute("""
                    INSERT INTO openrouter_settings 
                    (user_id, api_key, key_name, is_active, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (row[1], row[2], f"API Key {i+1}", is_active, row[3], row[4]))

    
    # Model Preferences table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS model_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL DEFAULT 'default',
            enabled_models TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(user_id)
        )
    """)
    
    # Model Usage Statistics table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS model_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL DEFAULT 'default',
            total_requests INTEGER DEFAULT 0,
            model_usage TEXT,
            last_used TEXT,
            UNIQUE(user_id)
        )
    """)
    
    # Status Checks table (legacy)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS status_checks (
            id TEXT PRIMARY KEY,
            client_name TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()
    
    print(f"✓ Database initialized at {DB_PATH}")

def get_connection():
    """Get a database connection"""
    return sqlite3.connect(DB_PATH)

def get_cursor():
    """Get a database cursor"""
    conn = get_connection()
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn, conn.cursor()

# Initialize database on import
if not DB_PATH.exists():
    init_database()
