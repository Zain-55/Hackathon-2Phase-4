"""
Database access layer with user ownership validation for MCP tools
"""

from typing import List, Optional, Dict, Any
from sqlmodel import select, update, delete
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import NoResultFound
from src.models.task import Task, TaskStatus
from fastapi import HTTPException


class TaskDatabaseAccess:
    """
    Database access layer for task operations with user ownership validation
    """

    @staticmethod
    async def create_task(
        session: AsyncSession,
        user_id: str,
        title: str,
        description: Optional[str] = None
    ) -> Task:
        """
        Create a new task for a specific user

        Args:
            session: Async database session
            user_id: ID of the user creating the task
            title: Title of the task
            description: Optional description of the task

        Returns:
            Created Task object
        """
        task = Task(
            user_id=user_id,
            title=title,
            description=description,
            completed=False  # Default to pending status
        )

        session.add(task)
        await session.commit()
        await session.refresh(task)

        return task

    @staticmethod
    async def get_user_tasks(session: AsyncSession, user_id: str) -> List[Task]:
        """
        Get all tasks for a specific user

        Args:
            session: Async database session
            user_id: ID of the user whose tasks to retrieve

        Returns:
            List of Task objects belonging to the user
        """
        statement = select(Task).where(Task.user_id == user_id)
        result = await session.exec(statement)
        return result.all()

    @staticmethod
    async def get_task_by_id_and_user(
        session: AsyncSession,
        task_id: int,
        user_id: str
    ) -> Optional[Task]:
        """
        Get a specific task by ID and user ID for ownership validation

        Args:
            session: Async database session
            task_id: ID of the task to retrieve
            user_id: ID of the user claiming ownership

        Returns:
            Task object if user owns the task, None otherwise
        """
        statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        result = await session.exec(statement)

        try:
            task = result.one()
            return task
        except NoResultFound:
            return None

    @staticmethod
    async def update_task(
        session: AsyncSession,
        task_id: int,
        user_id: str,
        **updates
    ) -> Optional[Task]:
        """
        Update a task if the user owns it

        Args:
            session: Async database session
            task_id: ID of the task to update
            user_id: ID of the user requesting the update
            **updates: Fields to update (title, description, completed, etc.)

        Returns:
            Updated Task object if user owns the task, None otherwise
        """
        # First check ownership
        task = await TaskDatabaseAccess.get_task_by_id_and_user(session, task_id, user_id)
        if not task:
            return None

        # Apply updates
        for field, value in updates.items():
            if hasattr(task, field):
                setattr(task, field, value)

        session.add(task)
        await session.commit()
        await session.refresh(task)

        return task

    @staticmethod
    async def delete_task(
        session: AsyncSession,
        task_id: int,
        user_id: str
    ) -> bool:
        """
        Delete a task if the user owns it

        Args:
            session: Async database session
            task_id: ID of the task to delete
            user_id: ID of the user requesting deletion

        Returns:
            True if deletion was successful, False if user doesn't own the task
        """
        # First check ownership
        task = await TaskDatabaseAccess.get_task_by_id_and_user(session, task_id, user_id)
        if not task:
            return False

        # Delete the task
        await session.delete(task)
        await session.commit()

        return True

    @staticmethod
    async def complete_task(
        session: AsyncSession,
        task_id: int,
        user_id: str
    ) -> Optional[Task]:
        """
        Mark a task as completed if the user owns it

        Args:
            session: Async database session
            task_id: ID of the task to mark as completed
            user_id: ID of the user requesting completion

        Returns:
            Updated Task object if user owns the task, None otherwise
        """
        # Update the completed status if user owns the task
        updated_task = await TaskDatabaseAccess.update_task(
            session, task_id, user_id, completed=True
        )

        return updated_task


# Helper functions for validation and error handling

async def validate_user_owns_task(
    session: AsyncSession,
    task_id: int,
    user_id: str
) -> bool:
    """
    Validate that a user owns a specific task

    Args:
        session: Async database session
        task_id: ID of the task to validate ownership for
        user_id: ID of the user claiming ownership

    Returns:
        True if user owns the task, raises HTTPException otherwise
    """
    task = await TaskDatabaseAccess.get_task_by_id_and_user(session, task_id, user_id)
    if not task:
        return False
    return True


async def require_user_owns_task(
    session: AsyncSession,
    task_id: int,
    user_id: str
) -> Task:
    """
    Require that a user owns a specific task, raising HTTPException if not

    Args:
        session: Async database session
        task_id: ID of the task to validate ownership for
        user_id: ID of the user claiming ownership

    Returns:
        Task object if user owns it

    Raises:
        HTTPException with 404 status if user doesn't own the task
    """
    task = await TaskDatabaseAccess.get_task_by_id_and_user(session, task_id, user_id)
    if not task:
        raise HTTPException(
            status_code=404,
            detail=f"Task with ID {task_id} not found for user {user_id}"
        )
    return task