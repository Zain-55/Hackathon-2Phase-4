from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlmodel import Session, select
from typing import Optional
from ..database import get_session
from ..models.user import User
from .deps import verify_token
from jose import JWTError
import os
import logging
from ..services.auth_service import AuthService

router = APIRouter()


@router.post("/auth/register")
def register_user(email: str = Form(...), password: str = Form(...), name: str = Form(None), session: Session = Depends(get_session)):
    """
    Register a new user account.
    Note: In a real implementation, this would integrate with Better Auth.
    For now, we'll create a local user for demo purposes.
    """
    logger = logging.getLogger(__name__)

    try:
        logger.info(f"Register attempt for email: {email}")

        # Log the incoming request data (be careful not to log passwords in production)
        logger.info(f"Incoming registration request - email: {email}, name: {name}")

        auth_service = AuthService(session)

        # Check if user already exists
        existing_user = auth_service.get_user_by_email(email)
        if existing_user:
            logger.warning(f"Registration failed: User already exists for email: {email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already exists"
            )

        # Create new user in local database
        try:
            user = auth_service.create_user(email, password, name)
            logger.info(f"User created successfully: {user.id}")
        except ValueError as e:
            logger.error(f"Registration failed: {str(e)} for email: {email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )

        # Create JWT token for the new user
        token_data = {"sub": user.id, "email": user.email, "name": user.name}
        access_token = auth_service.create_access_token(data=token_data)

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
            "name": user.name
        }
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log unexpected errors with full traceback
        logger.error(f"Unexpected error during registration: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during registration: {str(e)}"
        )


@router.post("/auth/login")
def login_user(email: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    """
    Authenticate user and return JWT token.
    Note: In a real implementation, this would integrate with Better Auth.
    For now, we'll authenticate against local database for demo purposes.
    """
    logger = logging.getLogger(__name__)

    try:
        logger.info(f"Login attempt for email: {email}")

        # Log the incoming request data (be careful not to log passwords in production)
        logger.info(f"Incoming login request - email: {email}")

        auth_service = AuthService(session)

        # Authenticate user against local database
        user = auth_service.authenticate_user(email, password)
        if not user:
            logger.warning(f"Login failed: Invalid credentials for email: {email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        logger.info(f"Login successful for user: {user.id}")

        # Create JWT token for authenticated user
        token_data = {"sub": user.id, "email": user.email, "name": user.name}
        access_token = auth_service.create_access_token(data=token_data)

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
            "name": user.name
        }
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log unexpected errors with full traceback
        logger.error(f"Unexpected error during login: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during login: {str(e)}"
        )


@router.post("/auth/logout")
def logout_user():
    """
    Logout user.
    """
    return {"message": "Logged out successfully"}


@router.get("/auth/me")
def get_current_user_details(
    token_data: dict = Depends(verify_token),
    session: Session = Depends(get_session)
):
    """
    Get current user details based on JWT token.
    """
    user_id = token_data.get("sub")
    email = token_data.get("email")

    # Fetch user details from the database
    statement = select(User).where(User.id == user_id)
    user = session.exec(statement).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "id": user.id,
        "email": user.email
    }