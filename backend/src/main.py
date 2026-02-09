# Import the bcrypt patch first to fix passlib compatibility issue
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bcrypt_patch import *  # noqa: F401, F403

from fastapi import FastAPI
from src.api import tasks, auth, chat
from src.database import engine
from sqlmodel import SQLModel
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request
import os
import logging

# Import MCP server with delayed import to avoid circular dependencies
def load_mcp_server():
    try:
        from src.mcp.server import mcp_server
        logging.info("MCP server loaded successfully")
        return mcp_server, True
    except ImportError as e:
        logging.warning(f"MCP server not available - {str(e)}")
        return None, False
    except Exception as e:
        logging.warning(f"MCP server failed to load - {str(e)}")
        return None, False

mcp_server, mcp_available = load_mcp_server()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Todo API", version="1.0.0")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error occurred: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors(),
            "body": exc.body
        }
    )

# Add CORS middleware - this must be added before any routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"],  # Frontend origins
    allow_credentials=True,  # Important for auth cookies/headers
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)


@app.on_event("startup")
def on_startup():
    # Create/update database tables with Neon DB compatibility
    import os
    from .database import engine
    from .models.user import User
    from .models.task import Task
    import time
    from sqlalchemy.exc import DisconnectionError, OperationalError, DatabaseError
    from psycopg2 import OperationalError as Psycopg2OperationalError

    # Check if we should skip table creation (for development with suspended Neon compute)
    skip_creation = os.getenv('SKIP_TABLE_CREATION_ON_STARTUP', '').lower() in ('true', '1', 'yes')

    if skip_creation:
        logger.info("Skipping table creation on startup (SKIP_TABLE_CREATION_ON_STARTUP is set)")
        return

    logger.info("Starting database table creation process...")

    # Attempt to create tables with enhanced retry logic for Neon DB
    max_retries = 10  # Increased for Neon compute wake-up
    base_delay = 3  # seconds
    max_delay = 60  # seconds (increased for Neon compute wake-up)

    for attempt in range(max_retries):
        try:
            logger.info(f"Attempting to create database tables (attempt {attempt + 1}/{max_retries})")

            # Test the connection first before attempting create_all
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                logger.info("Database connection test successful")

            # Now create tables
            SQLModel.metadata.create_all(engine)
            logger.info("Database tables created successfully!")
            break

        except (DisconnectionError, OperationalError, Psycopg2OperationalError, DatabaseError) as e:
            logger.error(f"Database connection error on attempt {attempt + 1}: {str(e)}")
            if attempt < max_retries - 1:
                # Exponential backoff with jitter to handle Neon compute wake-up
                import random
                delay = min(base_delay * (2 ** attempt) + random.uniform(0, 1), max_delay)
                logger.info(f"Waiting {delay:.1f}s before retry (Neon compute may be waking up)...")
                time.sleep(delay)
            else:
                logger.error("Max retries reached. Database connection failed. Consider using dev_server.py to start without table creation.")
                raise e

        except Exception as e:
            logger.error(f"Unexpected error on attempt {attempt + 1}: {str(e)}")
            if attempt < max_retries - 1:
                delay = min(base_delay * (2 ** attempt), max_delay)
                logger.info(f"Waiting {delay:.1f}s before retry...")
                time.sleep(delay)
            else:
                logger.error("Max retries reached. Unexpected error occurred.")
                raise e

# Include API routes
app.include_router(auth.router, prefix="/api", tags=["auth"])
app.include_router(tasks.router, prefix="/api", tags=["tasks"])
app.include_router(chat.router, prefix="/api", tags=["chat"])

# Mount MCP server if available
if mcp_available:
    app.mount("/mcp", mcp_server.asgi)


@app.get("/")
def read_root():
    return {"message": "Todo API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}