"""
TaskFlow — Pydantic domain models.
Task, User, Project with full validation.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"
    CANCELLED = "cancelled"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: str
    full_name: str = ""
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("username")
    @classmethod
    def username_must_be_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        if len(v) > 50:
            raise ValueError("Username must be at most 50 characters")
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")
        if not all(c in allowed for c in v):
            raise ValueError("Username can only contain letters, digits, underscores, hyphens")
        return v

    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, v: str) -> str:
        v = v.strip().lower()
        parts = v.split("@")
        if len(parts) != 2 or "." not in parts[1]:
            raise ValueError("Invalid email address")
        return v


# ---------------------------------------------------------------------------
# Task
# ---------------------------------------------------------------------------

class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    priority: Priority = Priority.MEDIUM
    assignee_id: Optional[str] = None
    project_id: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    due_date: Optional[datetime] = None
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None

    @field_validator("title")
    @classmethod
    def title_must_not_be_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Task title cannot be empty")
        if len(v) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        return v

    @field_validator("estimated_hours", "actual_hours")
    @classmethod
    def hours_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("Hours must be a positive number")
        return v

    @field_validator("tags")
    @classmethod
    def tags_must_be_clean(cls, v: list[str]) -> list[str]:
        # deduplicate and normalise
        seen: dict[str, None] = {}
        for tag in v:
            clean = tag.strip().lower()
            if clean:
                seen[clean] = None
        return list(seen)

    def is_overdue(self) -> bool:
        if self.due_date is None or self.status in (TaskStatus.DONE, TaskStatus.CANCELLED):
            return False
        return datetime.utcnow() > self.due_date

    def progress_ratio(self) -> Optional[float]:
        if self.estimated_hours is None or self.actual_hours is None:
            return None
        return round(self.actual_hours / self.estimated_hours, 2)


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------

class Project(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    owner_id: str
    member_ids: list[str] = Field(default_factory=list)
    task_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    max_tasks: int = 500

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Project name cannot be empty")
        if len(v) > 100:
            raise ValueError("Project name cannot exceed 100 characters")
        return v

    @field_validator("max_tasks")
    @classmethod
    def max_tasks_must_be_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("max_tasks must be at least 1")
        return v

    def is_at_capacity(self) -> bool:
        return len(self.task_ids) >= self.max_tasks

    def has_member(self, user_id: str) -> bool:
        return user_id == self.owner_id or user_id in self.member_ids


# ---------------------------------------------------------------------------
# Request/Response DTOs
# ---------------------------------------------------------------------------

class TaskCreateRequest(BaseModel):
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    assignee_id: Optional[str] = None
    project_id: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    due_date: Optional[datetime] = None
    estimated_hours: Optional[float] = None


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[Priority] = None
    assignee_id: Optional[str] = None
    tags: Optional[list[str]] = None
    due_date: Optional[datetime] = None
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None


class UserCreateRequest(BaseModel):
    username: str
    email: str
    full_name: str = ""


class ProjectCreateRequest(BaseModel):
    name: str
    description: str = ""
    owner_id: str
    max_tasks: int = 500
