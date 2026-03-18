"""Tests for the InMemoryStore and TaskFlowDatabase."""
from __future__ import annotations

import pytest

from app.database import InMemoryStore, TaskFlowDatabase
from app.models import Task, User


@pytest.fixture
def store():
    return InMemoryStore()


@pytest.fixture
def db():
    d = TaskFlowDatabase()
    yield d
    d.reset()


class TestInMemoryStore:
    def test_save_and_get(self, store):
        task = Task(title="Test task")
        store.save(task.id, task)
        assert store.get(task.id) == task

    def test_get_nonexistent_returns_none(self, store):
        assert store.get("nonexistent") is None

    def test_delete_existing_returns_true(self, store):
        task = Task(title="T")
        store.save(task.id, task)
        assert store.delete(task.id) is True

    def test_delete_nonexistent_returns_false(self, store):
        assert store.delete("ghost") is False

    def test_all_returns_all_entities(self, store):
        t1, t2 = Task(title="T1"), Task(title="T2")
        store.save(t1.id, t1)
        store.save(t2.id, t2)
        assert len(store.all()) == 2

    def test_count(self, store):
        store.save("a", Task(title="A"))
        store.save("b", Task(title="B"))
        assert store.count() == 2

    def test_clear_empties_store(self, store):
        store.save("a", Task(title="A"))
        store.clear()
        assert store.count() == 0

    def test_exists_true(self, store):
        task = Task(title="T")
        store.save(task.id, task)
        assert store.exists(task.id) is True

    def test_exists_false(self, store):
        assert store.exists("ghost") is False

    def test_overwrite_existing(self, store):
        task = Task(title="Original")
        store.save(task.id, task)
        updated = task.model_copy(update={"title": "Updated"})
        store.save(task.id, updated)
        assert store.get(task.id).title == "Updated"
        assert store.count() == 1


class TestTaskFlowDatabase:
    def test_initial_stores_are_empty(self, db):
        assert db.tasks.count() == 0
        assert db.users.count() == 0
        assert db.projects.count() == 0

    def test_reset_clears_all_stores(self, db):
        db.tasks.save("t1", Task(title="T"))
        db.users.save("u1", User(username="alice", email="a@b.com"))
        db.reset()
        assert db.tasks.count() == 0
        assert db.users.count() == 0

    def test_tasks_for_project(self, db):
        t1 = Task(title="T1", project_id="proj-1")
        t2 = Task(title="T2", project_id="proj-2")
        db.tasks.save(t1.id, t1)
        db.tasks.save(t2.id, t2)
        results = db.tasks_for_project("proj-1")
        assert len(results) == 1
        assert results[0].title == "T1"

    def test_tasks_for_user(self, db):
        t1 = Task(title="T1", assignee_id="user-1")
        t2 = Task(title="T2", assignee_id="user-2")
        db.tasks.save(t1.id, t1)
        db.tasks.save(t2.id, t2)
        results = db.tasks_for_user("user-1")
        assert len(results) == 1

    def test_tasks_by_status(self, db):
        from app.models import TaskStatus
        t1 = Task(title="T1", status=TaskStatus.DONE)
        t2 = Task(title="T2", status=TaskStatus.TODO)
        db.tasks.save(t1.id, t1)
        db.tasks.save(t2.id, t2)
        assert len(db.tasks_by_status(TaskStatus.DONE)) == 1

    def test_tasks_with_tag(self, db):
        t1 = Task(title="T1", tags=["bug", "backend"])
        t2 = Task(title="T2", tags=["feature"])
        db.tasks.save(t1.id, t1)
        db.tasks.save(t2.id, t2)
        assert len(db.tasks_with_tag("bug")) == 1
        assert len(db.tasks_with_tag("feature")) == 1
        assert len(db.tasks_with_tag("nonexistent")) == 0
