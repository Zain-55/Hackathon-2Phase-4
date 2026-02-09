"""
MCP Tools for Task Management

This module implements the core functionality for the five MCP tools
used in the Todo AI Chatbot for task management operations.
Each tool enforces user ownership validation and follows the
hackathon's response format requirements.
"""

from typing import Dict, Any, Optional
from src.models.task import Task
from src.mcp.database_access import TaskDatabaseAccess, require_user_owns_task
from src.mcp.session_manager import get_mcp_session
from sqlmodel.ext.asyncio.session import AsyncSession
import asyncio
from pydantic import BaseModel


__all__ = [
    "add_task_impl",
    "list_tasks_impl",
    "complete_task_impl",
    "delete_task_impl",
    "update_task_impl",
    "format_add_task_response",
    "format_list_tasks_response",
    "format_task_update_response",
    "format_error_response"
]


# Response formatting functions
def format_add_task_response(task: Task) -> Dict[str, Any]:
    """
    Format response for add_task operation
    """
    return {
        "task_id": task.id,
        "status": "success",
        "title": task.title,
        "description": task.description or "",
        "created_at": task.created_at.isoformat()
    }


def format_list_tasks_response(tasks: list) -> list:
    """
    Format response for list_tasks operation
    """
    return [
        {
            "task_id": task.id,
            "title": task.title,
            "description": task.description or "",
            "status": "completed" if task.completed else "pending",
            "created_at": task.created_at.isoformat()
        }
        for task in tasks
    ]


def format_task_update_response(task: Task, action: str = "updated") -> Dict[str, Any]:
    """
    Format response for task update operations (complete, update, delete)
    """
    status_map = {
        "complete": "completed",
        "delete": "deleted",
        "update": "success"
    }

    status = status_map.get(action, "success")

    response = {
        "task_id": task.id,
        "status": status
    }

    if action != "delete":
        response.update({
            "title": task.title,
            "description": task.description or "",
        })

        if action == "update":
            response["updated_status"] = "completed" if task.completed else "pending"
        elif action == "complete":
            response["message"] = f"Task {task.id} marked as completed"

    if action == "delete":
        response["message"] = f"Task {task.id} has been deleted"

    return response


def format_error_response(error_message: str, status_code: int = 400) -> Dict[str, Any]:
    """
    Format error response
    """
    return {
        "error": error_message,
        "status_code": status_code
    }


# Tool implementations

async def add_task_impl(
    user_id: str,
    title: str,
    description: Optional[str] = None
) -> Dict[str, Any]:
    """
    Implementation of the add_task tool that creates a new task for a user.

    This function handles the creation of a new task in the database while
    enforcing user ownership validation. The task is created with a default
    'pending' status (completed=False).

    Args:
        user_id (str): ID of the user creating the task (required for ownership validation)
        title (str): Title of the task (required, 1-255 characters)
        description (Optional[str]): Optional description of the task (up to 1000 characters)

    Returns:
        Dict[str, Any]: Formatted response dictionary containing:
            - task_id (int): ID of the created task
            - status (str): Operation status ("success")
            - title (str): Title of the created task
            - description (str): Description of the created task
            - created_at (str): ISO format timestamp of creation time

    Raises:
        Exception: If there's an error during database operation
    """
    try:
        async for session in get_mcp_session():
            # Create the task using database access layer
            task = await TaskDatabaseAccess.create_task(
                session=session,
                user_id=user_id,
                title=title,
                description=description
            )

            # Format and return the response
            return format_add_task_response(task)
    except Exception as e:
        return format_error_response(f"Failed to create task: {str(e)}")


async def list_tasks_impl(user_id: str) -> Dict[str, Any]:
    """
    Implementation of the list_tasks tool

    Args:
        user_id: ID of the user whose tasks to list

    Returns:
        List of user's tasks
    """
    try:
        async for session in get_mcp_session():
            # Get all tasks for the user
            tasks = await TaskDatabaseAccess.get_user_tasks(
                session=session,
                user_id=user_id
            )

            # Format and return the response
            return format_list_tasks_response(tasks)
    except Exception as e:
        return format_error_response(f"Failed to list tasks: {str(e)}")


async def complete_task_impl(user_id: str, task_id: int) -> Dict[str, Any]:
    """
    Implementation of the complete_task tool

    Args:
        user_id: ID of the user requesting completion
        task_id: ID of the task to complete

    Returns:
        Dictionary with completion result
    """
    try:
        async for session in get_mcp_session():
            # Complete the task using database access layer
            task = await TaskDatabaseAccess.complete_task(
                session=session,
                task_id=task_id,
                user_id=user_id
            )

            if not task:
                return format_error_response(
                    f"Task with ID {task_id} not found for user {user_id}",
                    404
                )

            # Format and return the response
            return format_task_update_response(task, "complete")
    except Exception as e:
        return format_error_response(f"Failed to complete task: {str(e)}")


async def delete_task_impl(user_id: str, task_id: int) -> Dict[str, Any]:
    """
    Implementation of the delete_task tool

    Args:
        user_id: ID of the user requesting deletion
        task_id: ID of the task to delete

    Returns:
        Dictionary with deletion result
    """
    try:
        async for session in get_mcp_session():
            # Check ownership first
            owned_task = await TaskDatabaseAccess.get_task_by_id_and_user(
                session=session,
                task_id=task_id,
                user_id=user_id
            )

            if not owned_task:
                return format_error_response(
                    f"Task with ID {task_id} not found for user {user_id}",
                    404
                )

            # Delete the task
            success = await TaskDatabaseAccess.delete_task(
                session=session,
                task_id=task_id,
                user_id=user_id
            )

            if success:
                return format_task_update_response(owned_task, "delete")
            else:
                return format_error_response(
                    f"Failed to delete task with ID {task_id}",
                    500
                )
    except Exception as e:
        return format_error_response(f"Failed to delete task: {str(e)}")


async def update_task_impl(
    user_id: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None
) -> Dict[str, Any]:
    """
    Implementation of the update_task tool

    Args:
        user_id: ID of the user requesting update
        task_id: ID of the task to update
        title: New title (optional)
        description: New description (optional)
        status: New status (pending or completed) (optional)

    Returns:
        Dictionary with update result
    """
    try:
        async for session in get_mcp_session():
            # Prepare update data
            updates = {}
            if title is not None:
                updates['title'] = title
            if description is not None:
                updates['description'] = description
            if status is not None:
                if status.lower() == 'completed':
                    updates['completed'] = True
                elif status.lower() == 'pending':
                    updates['completed'] = False

            # Update the task
            updated_task = await TaskDatabaseAccess.update_task(
                session=session,
                task_id=task_id,
                user_id=user_id,
                **updates
            )

            if not updated_task:
                return format_error_response(
                    f"Task with ID {task_id} not found for user {user_id}",
                    404
                )

            # Format and return the response
            return format_task_update_response(updated_task, "update")
    except Exception as e:
        return format_error_response(f"Failed to update task: {str(e)}")


# Pydantic models for parameter validation
class AddTaskParams(BaseModel):
    user_id: str
    title: str
    description: Optional[str] = None


class ListTasksParams(BaseModel):
    user_id: str


class CompleteTaskParams(BaseModel):
    user_id: str
    task_id: int


class DeleteTaskParams(BaseModel):
    user_id: str
    task_id: int


class UpdateTaskParams(BaseModel):
    user_id: str
    task_id: int
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


# Note: These tools will be registered with the MCP server in a separate file