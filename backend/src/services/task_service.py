from sqlmodel import Session, select
from typing import List, Optional
from ..models.task import Task, TaskBase
from ..models.user import User
from fastapi import HTTPException, status
from datetime import datetime, timezone


class TaskService:
    def __init__(self, session: Session):
        self.session = session

    def get_user_tasks(self, user_id: str, status_filter: Optional[str] = None, sort: Optional[str] = None) -> List[Task]:
        """Get all tasks for a specific user with optional filtering and sorting."""
        query = select(Task).where(Task.user_id == user_id)

        # Apply status filter if provided
        if status_filter:
            if status_filter.lower() == "completed":
                query = query.where(Task.completed == True)
            elif status_filter.lower() == "pending":
                query = query.where(Task.completed == False)

        # Apply sorting if provided
        if sort:
            if sort.lower() == "created_asc":
                query = query.order_by(Task.created_at.asc())
            elif sort.lower() == "created_desc":
                query = query.order_by(Task.created_at.desc())
            elif sort.lower() == "updated_asc":
                query = query.order_by(Task.updated_at.asc())
            elif sort.lower() == "updated_desc":
                query = query.order_by(Task.updated_at.desc())

        tasks = self.session.exec(query).all()
        return tasks

    def get_task_by_id(self, user_id: str, task_id: int) -> Optional[Task]:
        """Get a specific task by ID for a specific user."""
        query = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        task = self.session.exec(query).first()
        return task

    def create_task(self, user_id: str, task_data: TaskBase) -> Task:
        """Create a new task for a specific user."""
        task = Task(
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            completed=task_data.completed
        )
        try:
            self.session.add(task)
            self.session.flush()  # Ensure the insert happens
            self.session.commit()
            self.session.refresh(task)
            return task
        except Exception as e:
            self.session.rollback()
            raise e

    def update_task(self, user_id: str, task_id: int, task_data: TaskBase) -> Optional[Task]:
        """Update an existing task for a specific user."""
        task = self.get_task_by_id(user_id, task_id)
        if not task:
            return None

        # Update task fields
        task.title = task_data.title
        task.description = task_data.description
        task.completed = task_data.completed
        task.updated_at = datetime.now(timezone.utc)

        try:
            self.session.add(task)
            self.session.flush()
            self.session.commit()
            self.session.refresh(task)
            return task
        except Exception as e:
            self.session.rollback()
            raise e

    def patch_task(self, user_id: str, task_id: int, title: Optional[str] = None,
                   description: Optional[str] = None, completed: Optional[bool] = None) -> Optional[Task]:
        """Partially update a task for a specific user."""
        task = self.get_task_by_id(user_id, task_id)
        if not task:
            return None

        # Update only provided fields
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if completed is not None:
            task.completed = completed
        task.updated_at = datetime.now(timezone.utc)

        try:
            self.session.add(task)
            self.session.flush()
            self.session.commit()
            self.session.refresh(task)
            return task
        except Exception as e:
            self.session.rollback()
            raise e

    def delete_task(self, user_id: str, task_id: int) -> bool:
        """Delete a specific task for a specific user."""
        task = self.get_task_by_id(user_id, task_id)
        if not task:
            return False

        try:
            self.session.delete(task)
            self.session.flush()
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            raise e

    def validate_user_task_access(self, user_id: str, task_id: int) -> bool:
        """Validate that the user has access to the specified task."""
        task = self.get_task_by_id(user_id, task_id)
        return task is not None

    def validate_user_owns_task(self, user_id: str, task_id: int) -> bool:
        """Validate that the user owns the specified task."""
        task = self.get_task_by_id(user_id, task_id)
        return task is not None and task.user_id == user_id