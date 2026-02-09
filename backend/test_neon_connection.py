#!/usr/bin/env python3
"""
Test script to verify Neon DB connection
"""

import os
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

# Load environment variables
load_dotenv()

def test_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        print("ERROR: DATABASE_URL not found in environment variables")
        return False

    print(f"Testing connection to: {database_url}")

    if not database_url.startswith("postgresql://"):
        print("ERROR: This script is for PostgreSQL/Neon connections only")
        return False

    try:
        # Parse the connection string
        parsed = urlparse(database_url)

        # Extract connection parameters
        connection_params = {
            'host': parsed.hostname,
            'port': parsed.port or 5432,
            'database': parsed.path[1:],  # Remove leading '/'
            'user': parsed.username,
            'password': parsed.password
        }

        print(f"Connecting to host: {connection_params['host']}")
        print(f"Database: {connection_params['database']}")
        print(f"Port: {connection_params['port']}")

        # Establish connection
        conn = psycopg2.connect(**connection_params)
        cur = conn.cursor()

        # Test the connection
        cur.execute('SELECT version();')
        version = cur.fetchone()
        print(f"✓ Successfully connected to PostgreSQL!")
        print(f"PostgreSQL version: {version[0]}")

        # Test if tables exist
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public';
        """)
        tables = cur.fetchall()
        print(f"Tables in database: {[table[0] for table in tables]}")

        # Close connection
        cur.close()
        conn.close()
        print("✓ Connection test completed successfully!")
        return True

    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Neon DB Connection...")
    success = test_connection()
    if success:
        print("\n✓ Neon DB connection is working properly!")
    else:
        print("\n✗ Neon DB connection failed. Please check your connection string.")