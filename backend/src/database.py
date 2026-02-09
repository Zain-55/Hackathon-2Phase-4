from sqlmodel import create_engine, Session, SQLModel
from typing import Generator
import os
from dotenv import load_dotenv
import urllib.parse

load_dotenv()

# Database URL from environment variable
original_db_url = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")

# For Neon PostgreSQL, ensure we use the correct format
if original_db_url.startswith("postgresql://"):
    # Replace channel_binding parameter which may not be supported by psycopg2
    DATABASE_URL = original_db_url.replace("channel_binding=require", "")

    # Check if using pooled connection (recommended for Neon)
    if "-pooler." not in DATABASE_URL:
        print("WARNING: Using direct connection to Neon. Consider switching to pooled connection for better reliability.")
        print("Pooled connection URLs contain '-pooler.' before the region name.")
else:
    DATABASE_URL = original_db_url

# Create engine with proper connection pooling for PostgreSQL
engine = create_engine(
    DATABASE_URL,
    echo=True,                 # Set to False in production
    pool_pre_ping=True,        # Verify connections before use (critical for Neon)
    pool_recycle=300,          # Recycle connections every 5 minutes (before Neon suspends)
    pool_size=5,               # Number of connections to maintain
    max_overflow=10,           # Additional connections beyond pool_size
    pool_timeout=30,           # Timeout for getting connection from pool
    connect_args={
        "sslmode": "require",  # Required for Neon
        "connect_timeout": 10, # Connection timeout
        "application_name": "TodoApp",  # Helps identify connection in Neon logs
    }
)


def recreate_database():
    """Drop and recreate all tables - USE WITH CAUTION in production"""
    from .models.user import User
    from .models.task import Task

    # Drop all tables and recreate
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session