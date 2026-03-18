"""
TaskFlow — Business logic / service layer.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from app.database import TaskFlowDatabase
from app.models import (
    Priority,
    Project,
    ProjectCreateRequest,
    Task,
    TaskCreateRequest,
    TaskStatus,
    TaskUpdateRequest,
    User,
    UserCreateRequest,
)


class TaskServiceError(Exception):
    pass


class NotFoundError(TaskServiceError):
    pass


class ValidationError(TaskServiceError):
    pass


class CapacityError(TaskServiceError):
    pass


# ---------------------------------------------------------------------------
# User Service
# ---------------------------------------------------------------------------

class UserService:
    def __init__(self, db: TaskFlowDatabase) -> None:
        self._db = db

    def create(self, req: UserCreateRequest) -> User:
        # check username uniqueness
        for u in self._db.users.all():
            if u.username == req.username:
                raise ValidationError(f"Username '{req.username}' is already taken")
        user = User(username=req.username, email=req.email, full_name=req.full_name)
        return self._db.users.save(user.id, user)

    def get(self, user_id: str) -> User:
        user = self._db.users.get(user_id)
        if user is None:
            raise NotFoundError(f"User '{user_id}' not found")
        return user

    def deactivate(self, user_id: str) -> User:
        user = self.get(user_id)
        updated = user.model_copy(update={"is_active": False})
        return self._db.users.save(user_id, updated)

    def list_active(self) -> list[User]:
        return [u for u in self._db.users.all() if u.is_active]


# ---------------------------------------------------------------------------
# Task Service
# ---------------------------------------------------------------------------

class TaskService:
    def __init__(self, db: TaskFlowDatabase) -> None:
        self._db = db

    def create(self, req: TaskCreateRequest) -> Task:
        # validate assignee exists if provided
        if req.assignee_id and not self._db.users.exists(req.assignee_id):
            raise NotFoundError(f"Assignee '{req.assignee_id}' not found")

        # validate project exists and has capacity
        if req.project_id:
            project = self._db.projects.get(req.project_id)
            if project is None:
                raise NotFoundError(f"Project '{req.project_id}' not found")
            if project.is_at_capacity():
                raise CapacityError(
                    f"Project '{req.project_id}' is at max capacity ({project.max_tasks} tasks)"
                )

        task = Task(
            title=req.title,
            description=req.description,
            priority=req.priority,
            assignee_id=req.assignee_id,
            project_id=req.project_id,
            tags=req.tags,
            due_date=req.due_date,
            estimated_hours=req.estimated_hours,
        )
        saved = self._db.tasks.save(task.id, task)

        # register task in project
        if req.project_id:
            project = self._db.projects.get(req.project_id)
            updated_project = project.model_copy(
                update={"task_ids": project.task_ids + [task.id]}
            )
            self._db.projects.save(req.project_id, updated_project)

        return saved

    def get(self, task_id: str) -> Task:
        task = self._db.tasks.get(task_id)
        if task is None:
            raise NotFoundError(f"Task '{task_id}' not found")
        return task

    def update(self, task_id: str, req: TaskUpdateRequest) -> Task:
        task = self.get(task_id)
        changes: dict = {"updated_at": datetime.utcnow()}

        if req.title is not None:
            changes["title"] = req.title.strip()
            if not changes["title"]:
                raise ValidationError("Task title cannot be empty")

        if req.status is not None:
            changes["status"] = req.status

        if req.priority is not None:
            changes["priority"] = req.priority

        if req.description is not None:
            changes["description"] = req.description

        if req.assignee_id is not None:
            if not self._db.users.exists(req.assignee_id):
                raise NotFoundError(f"Assignee '{req.assignee_id}' not found")
            changes["assignee_id"] = req.assignee_id

        if req.tags is not None:
            changes["tags"] = req.tags

        if req.due_date is not None:
            changes["due_date"] = req.due_date

        if req.estimated_hours is not None:
            changes["estimated_hours"] = req.estimated_hours

        if req.actual_hours is not None:
            changes["actual_hours"] = req.actual_hours

        updated = task.model_copy(update=changes)
        return self._db.tasks.save(task_id, updated)

    def delete(self, task_id: str) -> bool:
        task = self.get(task_id)
        # remove from project if needed
        if task.project_id:
            project = self._db.projects.get(task.project_id)
            if project:
                updated_project = project.model_copy(
                    update={"task_ids": [t for t in project.task_ids if t != task_id]}
                )
                self._db.projects.save(task.project_id, updated_project)
        return self._db.tasks.delete(task_id)

    def transition_status(self, task_id: str, new_status: TaskStatus) -> Task:
        """Enforce allowed status transitions."""
        task = self.get(task_id)
        allowed: dict[TaskStatus, set[TaskStatus]] = {
            TaskStatus.TODO: {TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED},
            TaskStatus.IN_PROGRESS: {TaskStatus.REVIEW, TaskStatus.TODO, TaskStatus.CANCELLED},
            TaskStatus.REVIEW: {TaskStatus.DONE, TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED},
            TaskStatus.DONE: {TaskStatus.TODO},
            TaskStatus.CANCELLED: {TaskStatus.TODO},
        }
        if new_status not in allowed.get(task.status, set()):
            raise ValidationError(
                f"Cannot transition from '{task.status}' to '{new_status}'"
            )
        return self.update(task_id, TaskUpdateRequest(status=new_status))

    def filter(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        assignee_id: Optional[str] = None,
        project_id: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> list[Task]:
        tasks = self._db.tasks.all()
        if status:
            tasks = [t for t in tasks if t.status == status]
        if priority:
            tasks = [t for t in tasks if t.priority == priority]
        if assignee_id:
            tasks = [t for t in tasks if t.assignee_id == assignee_id]
        if project_id:
            tasks = [t for t in tasks if t.project_id == project_id]
        if tag:
            tasks = [t for t in tasks if tag.lower() in t.tags]
        return tasks

    def bulk_assign(self, task_ids: list[str], assignee_id: str) -> list[Task]:
        if not self._db.users.exists(assignee_id):
            raise NotFoundError(f"Assignee '{assignee_id}' not found")
        return [
            self.update(tid, TaskUpdateRequest(assignee_id=assignee_id))
            for tid in task_ids
            if self._db.tasks.exists(tid)
        ]

    def statistics(self) -> dict:
        tasks = self._db.tasks.all()
        total = len(tasks)
        by_status = {s.value: 0 for s in TaskStatus}
        by_priority = {p.value: 0 for p in Priority}
        for t in tasks:
            by_status[t.status] += 1
            by_priority[t.priority] += 1
        done = by_status.get("done", 0)
        completion_rate = round(done / total * 100, 1) if total else 0.0
        return {
            "total": total,
            "by_status": by_status,
            "by_priority": by_priority,
            "completion_rate": completion_rate,
        }


# ---------------------------------------------------------------------------
# Project Service
# ---------------------------------------------------------------------------

class ProjectService:
    def __init__(self, db: TaskFlowDatabase) -> None:
        self._db = db

    def create(self, req: ProjectCreateRequest) -> Project:
        if not self._db.users.exists(req.owner_id):
            raise NotFoundError(f"Owner '{req.owner_id}' not found")
        project = Project(
            name=req.name,
            description=req.description,
            owner_id=req.owner_id,
            max_tasks=req.max_tasks,
        )
        return self._db.projects.save(project.id, project)

    def get(self, project_id: str) -> Project:
        project = self._db.projects.get(project_id)
        if project is None:
            raise NotFoundError(f"Project '{project_id}' not found")
        return project

    def add_member(self, project_id: str, user_id: str) -> Project:
        project = self.get(project_id)
        if not self._db.users.exists(user_id):
            raise NotFoundError(f"User '{user_id}' not found")
        if user_id in project.member_ids or user_id == project.owner_id:
            return project  # already a member, idempotent
        updated = project.model_copy(
            update={"member_ids": project.member_ids + [user_id]}
        )
        return self._db.projects.save(project_id, updated)

    def remove_member(self, project_id: str, user_id: str) -> Project:
        project = self.get(project_id)
        if user_id == project.owner_id:
            raise ValidationError("Cannot remove the project owner")
        updated = project.model_copy(
            update={"member_ids": [m for m in project.member_ids if m != user_id]}
        )
        return self._db.projects.save(project_id, updated)

    def archive(self, project_id: str) -> Project:
        project = self.get(project_id)
        updated = project.model_copy(update={"is_active": False})
        return self._db.projects.save(project_id, updated)
