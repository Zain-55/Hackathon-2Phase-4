from fastapi import HTTPException, status
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def handle_error(detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
    """Generic error handler"""
    logger.error(detail)
    raise HTTPException(status_code=status_code, detail=detail)


def validate_user_access(user_id: str, requested_user_id: str) -> bool:
    """Validate that the user has access to the requested resource"""
    return user_id == requested_user_id


class ErrorResponse:
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        self.detail = detail
        self.status_code = status_code