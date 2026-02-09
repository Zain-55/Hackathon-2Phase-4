from contextlib import contextmanager
from sqlmodel import Session
from .database import engine
from typing import Generator


class DatabaseSessionManager:
    def __init__(self):
        self.engine = engine

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """
        Context manager to handle database sessions with proper cleanup.
        Ensures the session is closed after use.
        """
        session = Session(self.engine)
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_session_direct(self) -> Generator[Session, None, None]:
        """
        Direct session generator for use with FastAPI dependencies.
        """
        session = Session(self.engine)
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


# Global session manager instance
session_manager = DatabaseSessionManager()


def get_session() -> Generator[Session, None, None]:
    """
    Dependency function for FastAPI to get a database session.
    """
    yield from session_manager.get_session_direct()