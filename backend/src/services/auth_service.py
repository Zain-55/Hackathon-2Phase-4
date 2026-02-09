from sqlmodel import Session, select
from typing import Optional
from ..models.user import User
from fastapi import HTTPException, status
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
import os

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Get secret key from environment
SECRET_KEY = os.getenv("BETTER_AUTH_SECRET", "your-default-secret-key")
ALGORITHM = "HS256"


class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        # Ensure password length is within bcrypt's 72-byte limit
        if len(plain_password.encode('utf-8')) > 72:
            return False  # Reject login attempt with overly long password
        return pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str) -> str:
        # Ensure password length is within bcrypt's 72-byte limit
        if len(password.encode('utf-8')) > 72:
            raise ValueError("Password must be 72 bytes or less for bcrypt hashing")
        return pwd_context.hash(password)

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        statement = select(User).where(User.email == email)
        user = self.session.exec(statement).first()
        if not user or not self.verify_password(password, user.hashed_password):
            return None
        return user

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    def decode_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            return payload
        except JWTError:
            return None

    def get_user_by_email(self, email: str) -> Optional[User]:
        statement = select(User).where(User.email == email)
        return self.session.exec(statement).first()

    def validate_email_format(self, email: str) -> bool:
        """Validate email format using a simple regex"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def validate_password_strength(self, password: str) -> tuple[bool, str]:
        """Validate password strength and return (is_valid, error_message)"""
        if len(password) < 6:
            return False, "Password must be at least 6 characters long"

        if len(password) > 128:  # Reasonable upper limit for security
            return False, "Password must be less than 128 characters"

        return True, ""

    def create_user(self, email: str, password: str, name: Optional[str] = None) -> User:
        # Validate email format
        if not self.validate_email_format(email):
            raise ValueError("Invalid email format")

        # Validate password strength
        is_valid, error_msg = self.validate_password_strength(password)
        if not is_valid:
            raise ValueError(error_msg)

        hashed_password = self.get_password_hash(password)
        user = User(email=email, name=name, hashed_password=hashed_password)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user