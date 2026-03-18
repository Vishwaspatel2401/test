"""Tests for TaskFlow domain models."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest
from pydantic import ValidationError

from app.models import (
    Priority,
    Project,
    Task,
    TaskCreateRequest,
    TaskStatus,
    TaskUpdateRequest,
    User,
    UserCreateRequest,
)


# ---------------------------------------------------------------------------
# User model tests
# ---------------------------------------------------------------------------

class TestUserModel:
    def test_valid_user_created(self):
        user = User(username="john_doe", email="john@example.com")
        assert user.username == "john_doe"
        assert user.email == "john@example.com"
        assert user.is_active is True
        assert user.id is not None

    def test_email_is_lowercased(self):
        user = User(username="alice", email="Alice@Example.COM")
        assert user.email == "alice@example.com"

    def test_username_too_short_raises(self):
        with pytest.raises(ValidationError, match="at least 3 characters"):
            User(username="ab", email="a@b.com")

    def test_username_too_long_raises(self):
        with pytest.raises(ValidationError, match="at most 50 characters"):
            User(username="a" * 51, email="a@b.com")

    def test_invalid_email_raises(self):
        with pytest.raises(ValidationError, match="Invalid email"):
            User(username="alice", email="not-an-email")

    def test_username_with_invalid_chars_raises(self):
        with pytest.raises(ValidationError):
            User(username="user name!", email="a@b.com")

    def test_unique_ids_generated(self):
        u1 = User(username="user1", email="u1@x.com")
        u2 = User(username="user2", email="u2@x.com")
        assert u1.id != u2.id


# ---------------------------------------------------------------------------
# Task model tests
# ---------------------------------------------------------------------------

class TestTaskModel:
    def test_valid_task_created(self):
        task = Task(title="Fix login bug")
        assert task.title == "Fix login bug"
        assert task.status == TaskStatus.TODO
        assert task.priority == Priority.MEDIUM
        assert task.tags == []

    def test_title_is_stripped(self):
        task = Task(title="  Fix bug  ")
        assert task.title == "Fix bug"

    def test_empty_title_raises(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            Task(title="   ")

    def test_title_too_long_raises(self):
        with pytest.raises(ValidationError, match="200 characters"):
            Task(title="x" * 201)

    def test_negative_hours_raises(self):
        with pytest.raises(ValidationError, match="positive"):
            Task(title="Task", estimated_hours=-1.0)

    def test_zero_hours_raises(self):
        with pytest.raises(ValidationError, match="positive"):
            Task(title="Task", estimated_hours=0.0)

    def test_tags_are_deduplicated(self):
        task = Task(title="Task", tags=["bug", "Bug", "BUG", "feature"])
        assert sorted(task.tags) == ["bug", "feature"]

    def test_tags_are_lowercased(self):
        task = Task(title="Task", tags=["Backend", "API"])
        assert "backend" in task.tags
        assert "api" in task.tags

    def test_is_overdue_false_when_no_due_date(self):
        task = Task(title="Task")
        assert task.is_overdue() is False

    def test_is_overdue_false_when_done(self):
        past = datetime.utcnow() - timedelta(days=1)
        task = Task(title="Task", due_date=past, status=TaskStatus.DONE)
        assert task.is_overdue() is False

    def test_is_overdue_true_when_past_due(self):
        past = datetime.utcnow() - timedelta(days=1)
        task = Task(title="Task", due_date=past, status=TaskStatus.IN_PROGRESS)
        assert task.is_overdue() is True

    def test_progress_ratio_none_when_missing_hours(self):
        task = Task(title="Task", estimated_hours=10.0)
        assert task.progress_ratio() is None

    def test_progress_ratio_calculated_correctly(self):
        task = Task(title="Task", estimated_hours=10.0, actual_hours=5.0)
        assert task.progress_ratio() == 0.5

    def test_default_status_is_todo(self):
        task = Task(title="Task")
        assert task.status == TaskStatus.TODO

    def test_high_priority_task(self):
        task = Task(title="Urgent", priority=Priority.CRITICAL)
        assert task.priority == Priority.CRITICAL


# ---------------------------------------------------------------------------
# Project model tests
# ---------------------------------------------------------------------------

class TestProjectModel:
    def test_valid_project_created(self):
        project = Project(name="TaskFlow v2", owner_id="user-1")
        assert project.name == "TaskFlow v2"
        assert project.is_active is True
        assert project.task_ids == []
        assert project.max_tasks == 500

    def test_empty_name_raises(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            Project(name="", owner_id="user-1")

    def test_name_too_long_raises(self):
        with pytest.raises(ValidationError, match="100 characters"):
            Project(name="x" * 101, owner_id="user-1")

    def test_max_tasks_must_be_positive(self):
        with pytest.raises(ValidationError, match="at least 1"):
            Project(name="P", owner_id="u", max_tasks=0)

    def test_is_at_capacity_false_when_empty(self):
        project = Project(name="P", owner_id="u", max_tasks=2)
        assert project.is_at_capacity() is False

    def test_is_at_capacity_true_when_full(self):
        project = Project(name="P", owner_id="u", max_tasks=2,
                          task_ids=["t1", "t2"])
        assert project.is_at_capacity() is True

    def test_has_member_owner_returns_true(self):
        project = Project(name="P", owner_id="owner-1")
        assert project.has_member("owner-1") is True

    def test_has_member_non_member_returns_false(self):
        project = Project(name="P", owner_id="owner-1")
        assert project.has_member("stranger") is False

    def test_has_member_added_member_returns_true(self):
        project = Project(name="P", owner_id="owner-1", member_ids=["member-1"])
        assert project.has_member("member-1") is True
