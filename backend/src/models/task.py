from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone
from enum import Enum
from pydantic import field_validator


def get_utc_now():
    return datetime.now(timezone.utc)


class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class TaskBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)

    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Title cannot be empty or whitespace only')
        if len(v) > 255:
            raise ValueError('Title must be less than 255 characters')
        return v.strip()

    @field_validator('description', mode='before')
    @classmethod
    def validate_description(cls, v):
        if v is not None and len(str(v)) > 1000:
            raise ValueError('Description must be less than 1000 characters')
        return v


class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key='user.id', index=True)  # Index for efficient user-based queries
    completed: bool = Field(default=False, index=True)  # Index for efficient status-based queries
    created_at: datetime = Field(default_factory=get_utc_now, index=True)
    updated_at: datetime = Field(default_factory=get_utc_now)

    # Relationship with User
    # user: User = Relationship(back_populates="tasks")