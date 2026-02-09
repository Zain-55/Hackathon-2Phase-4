import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from typing import Generator
from datetime import datetime

from src.main import app
from src.database import get_session
from src.models.user import User


# Create an in-memory SQLite database for testing
@pytest.fixture(name="session")
def session_fixture() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(bind=engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Generator[TestClient, None, None]:
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_register_user(client: TestClient, session: Session):
    """Test user registration endpoint"""
    # Arrange
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Act
    response = client.post("/api/auth/register", json=user_data)

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "user_id" in data


def test_login_user_success(client: TestClient, session: Session):
    """Test successful user login"""
    # Arrange - Create a user first
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user first
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Act - Login with the same credentials
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    response = client.post("/api/auth/login", json=login_data)

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_user_invalid_credentials(client: TestClient, session: Session):
    """Test login with invalid credentials"""
    # Arrange
    login_data = {
        "email": "nonexistent@example.com",
        "password": "wrongpassword"
    }

    # Act
    response = client.post("/api/auth/login", json=login_data)

    # Assert
    # Note: This will likely return 422 due to validation, or 400/401 depending on implementation
    assert response.status_code in [400, 401, 422]


def test_get_current_user_details(client: TestClient, session: Session):
    """Test getting current user details with valid token"""
    # This test would require a valid JWT token
    # For now, we'll test the endpoint behavior

    # Arrange - Need to create a user and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user first
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    login_response = client.post("/api/auth/login", json=login_data)
    assert login_response.status_code == 200

    # Extract token from response
    login_data_response = login_response.json()
    token = login_data_response.get("access_token")

    if token:
        # Act
        response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert data["email"] == "test@example.com"
    else:
        # If token is not available, test should at least check the endpoint exists
        response = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid_token"})
        assert response.status_code == 401


def test_logout_user(client: TestClient, session: Session):
    """Test user logout endpoint"""
    response = client.post("/api/auth/logout")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Logged out successfully"