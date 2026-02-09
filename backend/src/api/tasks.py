from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session
from typing import List, Optional
from ..database import get_session
from ..models.task import Task, TaskBase
from ..models.user import User
from ..services.task_service import TaskService
from .deps import get_current_user
from ..utils import handle_error

router = APIRouter()


@router.get("/tasks")
def get_user_tasks(
    status_filter: Optional[str] = Query(None, regex="^(completed|pending|all)$"),
    sort: Optional[str] = Query(None, regex="^(created_asc|created_desc|updated_asc|updated_desc)$"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve all tasks for the authenticated user.
    """
    user_id = current_user.id  # Get user_id from the authenticated user

    task_service = TaskService(session)
    tasks = task_service.get_user_tasks(user_id, status_filter, sort)

    return tasks


@router.post("/tasks", response_model=Task)
def create_task(
    task_data: TaskBase,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task for the authenticated user.
    """
    user_id = current_user.id  # Get user_id from the authenticated user

    task_service = TaskService(session)
    new_task = task_service.create_task(user_id, task_data)

    return new_task


@router.get("/tasks/{task_id}")
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve a specific task by ID for the authenticated user.
    """
    user_id = current_user.id  # Get user_id from the authenticated user

    task_service = TaskService(session)
    task = task_service.get_task_by_id(user_id, task_id)

    if not task:
        handle_error("Task not found", status.HTTP_404_NOT_FOUND)

    return task


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task_data: TaskBase,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing task for the authenticated user.
    """
    user_id = current_user.id  # Get user_id from the authenticated user

    task_service = TaskService(session)
    updated_task = task_service.update_task(user_id, task_id, task_data)

    if not updated_task:
        handle_error("Task not found", status.HTTP_404_NOT_FOUND)

    return updated_task


@router.patch("/tasks/{task_id}")
def patch_task(
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    completed: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Partially update a task for the authenticated user (especially for toggling completion status).
    """
    user_id = current_user.id  # Get user_id from the authenticated user

    task_service = TaskService(session)
    updated_task = task_service.patch_task(user_id, task_id, title, description, completed)

    if not updated_task:
        handle_error("Task not found", status.HTTP_404_NOT_FOUND)

    return updated_task


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a specific task for the authenticated user.
    """
    user_id = current_user.id  # Get user_id from the authenticated user

    task_service = TaskService(session)
    success = task_service.delete_task(user_id, task_id)

    if not success:
        handle_error("Task not found", status.HTTP_404_NOT_FOUND)

    return {"message": "Task deleted successfully"}