"""
Async SQLModel session management for MCP tools
"""

from contextlib import asynccontextmanager
from sqlmodel.ext.asyncio.session import AsyncSession
from ..database import get_session, engine
from typing import AsyncGenerator
import os


# Use the existing engine from the main application which is already configured properly
async def get_mcp_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get async session for MCP tools
    This uses the existing database configuration from the main app
    """
    async with AsyncSession(engine) as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# For backward compatibility
def get_sync_session():
    """
    Get a synchronous session if needed (fallback)
    """
    return get_session()