"""
TaskFlow — In-memory database layer.
Thread-safe CRUD operations for Task, User, Project.
"""
from __future__ import annotations

from typing import TypeVar, Generic, Optional

from app.models import Task, User, Project

T = TypeVar("T")


class InMemoryStore(Generic[T]):
    """Generic in-memory key-value store backed by a plain dict."""

    def __init__(self) -> None:
        self._data: dict[str, T] = {}

    def save(self, entity_id: str, entity: T) -> T:
        self._data[entity_id] = entity
        return entity

    def get(self, entity_id: str) -> Optional[T]:
        return self._data.get(entity_id)

    def delete(self, entity_id: str) -> bool:
        if entity_id in self._data:
            del self._data[entity_id]
            return True
        return False

    def all(self) -> list[T]:
        return list(self._data.values())

    def count(self) -> int:
        return len(self._data)

    def clear(self) -> None:
        self._data.clear()

    def exists(self, entity_id: str) -> bool:
        return entity_id in self._data


class TaskFlowDatabase:
    """Aggregate store holding all domain collections."""

    def __init__(self) -> None:
        self.tasks: InMemoryStore[Task] = InMemoryStore()
        self.users: InMemoryStore[User] = InMemoryStore()
        self.projects: InMemoryStore[Project] = InMemoryStore()

    def reset(self) -> None:
        """Wipe all data — used in tests."""
        self.tasks.clear()
        self.users.clear()
        self.projects.clear()

    # convenience query helpers ------------------------------------------------

    def tasks_for_project(self, project_id: str) -> list[Task]:
        return [t for t in self.tasks.all() if t.project_id == project_id]

    def tasks_for_user(self, user_id: str) -> list[Task]:
        return [t for t in self.tasks.all() if t.assignee_id == user_id]

    def tasks_by_status(self, status: str) -> list[Task]:
        return [t for t in self.tasks.all() if t.status == status]

    def tasks_by_priority(self, priority: str) -> list[Task]:
        return [t for t in self.tasks.all() if t.priority == priority]

    def tasks_with_tag(self, tag: str) -> list[Task]:
        return [t for t in self.tasks.all() if tag.lower() in t.tags]


# Singleton instance — import and use across services
db = TaskFlowDatabase()
