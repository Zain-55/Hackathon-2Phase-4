#!/usr/bin/env python3
"""
Database migration script to add missing 'name' column to user table
"""

import sqlite3
from pathlib import Path

def migrate_database():
    db_path = Path("todo_app.db")

    if not db_path.exists():
        print(f"Database file {db_path} does not exist.")
        return

    print(f"Migrating database schema for {db_path}")

    # Connect to the database
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    try:
        # Check if 'name' column exists
        cursor.execute("PRAGMA table_info(user)")
        columns = [column[1] for column in cursor.fetchall()]

        if 'name' in columns:
            print("Column 'name' already exists in user table.")
            return

        # Add the 'name' column
        cursor.execute("ALTER TABLE user ADD COLUMN name TEXT DEFAULT NULL")
        print("Successfully added 'name' column to user table.")

        # Commit changes
        conn.commit()
        print("Migration completed successfully!")

    except sqlite3.Error as e:
        print(f"Error during migration: {e}")
        conn.rollback()

    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()