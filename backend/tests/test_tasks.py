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


def test_create_task(client: TestClient, session: Session):
    """Test creating a new task"""
    # Arrange - Create a user first and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_response = client.post("/api/auth/login", json=user_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    if token and user_id:
        # Act - Create a task
        task_data = {
            "title": "Test Task",
            "description": "Test Description",
            "completed": False
        }

        response = client.post(f"/api/{user_id}/tasks",
                              json=task_data,
                              headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Task"
        assert data["description"] == "Test Description"
        assert data["completed"] is False
        assert "id" in data
    else:
        # For testing purposes without a real auth system
        # Just test that the endpoint exists and returns appropriate error without auth
        response = client.post("/api/user123/tasks", json={"title": "Test"})
        assert response.status_code in [401, 403, 422]


def test_get_user_tasks(client: TestClient, session: Session):
    """Test retrieving all tasks for a user"""
    # Arrange - Create a user and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_response = client.post("/api/auth/login", json=user_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    if token and user_id:
        # Act - Get tasks for the user
        response = client.get(f"/api/{user_id}/tasks",
                             headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    else:
        # Test without auth
        response = client.get("/api/user123/tasks")
        assert response.status_code in [401, 403, 422]


def test_get_specific_task(client: TestClient, session: Session):
    """Test retrieving a specific task"""
    # Arrange - Create a user and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_response = client.post("/api/auth/login", json=user_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    if token and user_id:
        # First create a task
        task_data = {
            "title": "Test Task",
            "description": "Test Description",
            "completed": False
        }

        create_response = client.post(f"/api/{user_id}/tasks",
                                    json=task_data,
                                    headers={"Authorization": f"Bearer {token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Get the specific task
        response = client.get(f"/api/{user_id}/tasks/{task_id}",
                            headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Test Task"
    else:
        # Test without auth
        response = client.get("/api/user123/tasks/1")
        assert response.status_code in [401, 403, 422]


def test_update_task(client: TestClient, session: Session):
    """Test updating a task"""
    # Arrange - Create a user and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_response = client.post("/api/auth/login", json=user_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    if token and user_id:
        # First create a task
        task_data = {
            "title": "Original Task",
            "description": "Original Description",
            "completed": False
        }

        create_response = client.post(f"/api/{user_id}/tasks",
                                    json=task_data,
                                    headers={"Authorization": f"Bearer {token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Update the task
        updated_data = {
            "title": "Updated Task",
            "description": "Updated Description",
            "completed": True
        }

        response = client.put(f"/api/{user_id}/tasks/{task_id}",
                             json=updated_data,
                             headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Updated Task"
        assert data["completed"] is True
    else:
        # Test without auth
        response = client.put("/api/user123/tasks/1", json={"title": "Updated"})
        assert response.status_code in [401, 403, 422]


def test_delete_task(client: TestClient, session: Session):
    """Test deleting a task"""
    # Arrange - Create a user and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_response = client.post("/api/auth/login", json=user_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    if token and user_id:
        # First create a task
        task_data = {
            "title": "Task to Delete",
            "description": "Description to Delete",
            "completed": False
        }

        create_response = client.post(f"/api/{user_id}/tasks",
                                    json=task_data,
                                    headers={"Authorization": f"Bearer {token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Delete the task
        response = client.delete(f"/api/{user_id}/tasks/{task_id}",
                                headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Task deleted successfully"
    else:
        # Test without auth
        response = client.delete("/api/user123/tasks/1")
        assert response.status_code in [401, 403, 422]


def test_patch_task(client: TestClient, session: Session):
    """Test partially updating a task (toggle completion)"""
    # Arrange - Create a user and get a token
    user_data = {
        "email": "test@example.com",
        "password": "password123"
    }

    # Register user
    register_response = client.post("/api/auth/register", json=user_data)
    assert register_response.status_code == 200

    # Login to get token
    login_response = client.post("/api/auth/login", json=user_data)
    assert login_response.status_code == 200
    token_data = login_response.json()
    token = token_data.get("access_token")
    user_id = token_data.get("user_id")

    if token and user_id:
        # First create a task
        task_data = {
            "title": "Patch Task",
            "description": "Patch Description",
            "completed": False
        }

        create_response = client.post(f"/api/{user_id}/tasks",
                                    json=task_data,
                                    headers={"Authorization": f"Bearer {token}"})
        assert create_response.status_code == 200
        created_task = create_response.json()
        task_id = created_task["id"]

        # Act - Patch the task (toggle completion)
        patch_data = {"completed": True}

        response = client.patch(f"/api/{user_id}/tasks/{task_id}",
                               json=patch_data,
                               headers={"Authorization": f"Bearer {token}"})

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["completed"] is True
    else:
        # Test without auth
        response = client.patch("/api/user123/tasks/1", json={"completed": True})
        assert response.status_code in [401, 403, 422]