#!/usr/bin/env python3
"""
Test script to verify Neon DB connection with different methods
"""

import os
from dotenv import load_dotenv
import psycopg2
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("ERROR: DATABASE_URL not found in environment variables")
    exit(1)

print(f"Testing connection to: {DATABASE_URL}")
print("=" * 50)

# Test 1: Direct psycopg2 connection
print("1. Testing direct psycopg2 connection...")
try:
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute("SELECT 1")
    result = cur.fetchone()
    print(f"   ✓ psycopg2 direct connect OK: {result[0]}")
    cur.close()
    conn.close()
except Exception as e:
    print(f"   ✗ psycopg2 error: {e}")

print()

# Test 2: SQLAlchemy engine with minimal configuration
print("2. Testing SQLAlchemy engine with minimal config...")
try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        value = result.scalar()
        print(f"   ✓ SQLAlchemy basic connect OK: {value}")
except Exception as e:
    print(f"   ✗ SQLAlchemy basic error: {e}")

print()

# Test 3: SQLAlchemy engine with Neon-optimized configuration
print("3. Testing SQLAlchemy engine with Neon-optimized config...")
try:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        connect_args={
            "sslmode": "require",
            "connect_timeout": 15,
        }
    )

    # Test multiple connections to simulate real usage
    for i in range(3):
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            value = result.scalar()
            print(f"   ✓ SQLAlchemy optimized connect #{i+1} OK: {value}")

        # Brief pause to simulate realistic usage patterns
        import time
        time.sleep(0.1)

except Exception as e:
    print(f"   ✗ SQLAlchemy optimized error: {e}")

print()

# Test 4: Simulate the startup scenario (create_all)
print("4. Testing create_all simulation (like startup)...")
try:
    from sqlmodel import SQLModel
    from src.models.user import User
    from src.models.task import Task

    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        connect_args={
            "sslmode": "require",
            "connect_timeout": 15,
        }
    )

    print("   Attempting to create tables...")
    SQLModel.metadata.create_all(engine)
    print("   ✓ create_all successful!")

except Exception as e:
    print(f"   ✗ create_all error: {e}")

print()
print("=" * 50)
print("Test completed!")