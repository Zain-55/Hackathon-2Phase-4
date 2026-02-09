import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from typing import Generator
from datetime import datetime

from src.main import app
from src.database import get_session
from src.models.user import User
from src.models.task import Task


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


def test_user_cannot_access_other_users_tasks(client: TestClient, session: Session):
    """Test that a user cannot access tasks belonging to another user"""
    # Arrange - Create two different users
    user1_data = {
        "email": "user1@example.com",
        "password": "password123"
    }
    user2_data = {
        "email": "user2@example.com",
        "password": "password123"
    }

    # Register both users
    register_response1 = client.post("/api/auth/register", json=user1_data)
    assert register_response1.status_code == 200

    register_response2 = client.post("/api/auth/register", json=user2_data)
    assert register_response2.status_code == 200

    # Login as user1 and create a task
    login_response1 = client.post("/api/auth/login", json=user1_data)
    assert login_response1.status_code == 200
    user1_token_data = login_response1.json()
    user1_token = user1_token_data.get("access_token")
    user1_id = user1_token_data.get("user_id")

    # Login as user2 and create a task
    login_response2 = client.post("/api/auth/login", json=user2_data)
    assert login_response2.status_code == 200
    user2_token_data = login_response2.json()
    user2_token = user2_token_data.get("access_token")
    user2_id = user2_token_data.get("user_id")

    # Create a task for user1
    if user1_token and user1_id:
        task_data = {
            "title": "User1's Task",
            "description": "User1's Description",
            "completed": False
        }

        create_response = client.post(f"/api/{user1_id}/tasks",
                                   json=task_data,
                                   headers={"Authorization": f"Bearer {user1_token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Try to access user1's task using user2's token
        response = client.get(f"/api/{user1_id}/tasks/{task_id}",
                             headers={"Authorization": f"Bearer {user2_token}"})

        # Assert - User2 should not be able to access User1's task
        # This should return either 403 (Forbidden) or 404 (Not Found) to prevent enumeration
        assert response.status_code in [403, 404]


def test_user_cannot_modify_other_users_tasks(client: TestClient, session: Session):
    """Test that a user cannot modify tasks belonging to another user"""
    # Arrange - Create two different users
    user1_data = {
        "email": "user1@example.com",
        "password": "password123"
    }
    user2_data = {
        "email": "user2@example.com",
        "password": "password123"
    }

    # Register both users
    register_response1 = client.post("/api/auth/register", json=user1_data)
    assert register_response1.status_code == 200

    register_response2 = client.post("/api/auth/register", json=user2_data)
    assert register_response2.status_code == 200

    # Login as user1 and create a task
    login_response1 = client.post("/api/auth/login", json=user1_data)
    assert login_response1.status_code == 200
    user1_token_data = login_response1.json()
    user1_token = user1_token_data.get("access_token")
    user1_id = user1_token_data.get("user_id")

    # Login as user2
    login_response2 = client.post("/api/auth/login", json=user2_data)
    assert login_response2.status_code == 200
    user2_token_data = login_response2.json()
    user2_token = user2_token_data.get("access_token")
    user2_id = user2_token_data.get("user_id")

    # Create a task for user1
    if user1_token and user1_id:
        task_data = {
            "title": "User1's Task",
            "description": "User1's Description",
            "completed": False
        }

        create_response = client.post(f"/api/{user1_id}/tasks",
                                   json=task_data,
                                   headers={"Authorization": f"Bearer {user1_token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Try to update user1's task using user2's token
        updated_data = {
            "title": "Modified by User2",
            "description": "User2 tried to modify",
            "completed": True
        }

        response = client.put(f"/api/{user1_id}/tasks/{task_id}",
                             json=updated_data,
                             headers={"Authorization": f"Bearer {user2_token}"})

        # Assert - User2 should not be able to modify User1's task
        assert response.status_code in [403, 404]


def test_user_cannot_delete_other_users_tasks(client: TestClient, session: Session):
    """Test that a user cannot delete tasks belonging to another user"""
    # Arrange - Create two different users
    user1_data = {
        "email": "user1@example.com",
        "password": "password123"
    }
    user2_data = {
        "email": "user2@example.com",
        "password": "password123"
    }

    # Register both users
    register_response1 = client.post("/api/auth/register", json=user1_data)
    assert register_response1.status_code == 200

    register_response2 = client.post("/api/auth/register", json=user2_data)
    assert register_response2.status_code == 200

    # Login as user1 and create a task
    login_response1 = client.post("/api/auth/login", json=user1_data)
    assert login_response1.status_code == 200
    user1_token_data = login_response1.json()
    user1_token = user1_token_data.get("access_token")
    user1_id = user1_token_data.get("user_id")

    # Login as user2
    login_response2 = client.post("/api/auth/login", json=user2_data)
    assert login_response2.status_code == 200
    user2_token_data = login_response2.json()
    user2_token = user2_token_data.get("access_token")
    user2_id = user2_token_data.get("user_id")

    # Create a task for user1
    if user1_token and user1_id:
        task_data = {
            "title": "User1's Task",
            "description": "User1's Description",
            "completed": False
        }

        create_response = client.post(f"/api/{user1_id}/tasks",
                                   json=task_data,
                                   headers={"Authorization": f"Bearer {user1_token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Try to delete user1's task using user2's token
        response = client.delete(f"/api/{user1_id}/tasks/{task_id}",
                               headers={"Authorization": f"Bearer {user2_token}"})

        # Assert - User2 should not be able to delete User1's task
        assert response.status_code in [403, 404]


def test_unauthenticated_request_to_protected_endpoint(client: TestClient, session: Session):
    """Test that unauthenticated requests to protected endpoints return 401"""
    # Act - Try to access a protected endpoint without authentication
    response = client.get("/api/user123/tasks")

    # Assert - Should return 401 Unauthorized
    assert response.status_code == 401


def test_invalid_token_to_protected_endpoint(client: TestClient, session: Session):
    """Test that requests with invalid tokens to protected endpoints return 401"""
    # Act - Try to access a protected endpoint with an invalid token
    response = client.get("/api/user123/tasks",
                         headers={"Authorization": "Bearer invalid_token_here"})

    # Assert - Should return 401 Unauthorized
    assert response.status_code == 401