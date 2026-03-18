"""Tests for TaskFlow service layer."""
from __future__ import annotations

import pytest

from app.database import TaskFlowDatabase
from app.models import (
    Priority,
    ProjectCreateRequest,
    TaskCreateRequest,
    TaskStatus,
    TaskUpdateRequest,
    UserCreateRequest,
)
from app.services import (
    CapacityError,
    NotFoundError,
    ProjectService,
    TaskService,
    UserService,
    ValidationError,
)


@pytest.fixture
def db():
    d = TaskFlowDatabase()
    yield d
    d.reset()


@pytest.fixture
def user_svc(db):
    return UserService(db)


@pytest.fixture
def task_svc(db):
    return TaskService(db)


@pytest.fixture
def project_svc(db):
    return ProjectService(db)


@pytest.fixture
def user(user_svc):
    return user_svc.create(UserCreateRequest(username="alice", email="alice@test.com"))


@pytest.fixture
def project(project_svc, user):
    return project_svc.create(ProjectCreateRequest(name="Alpha", owner_id=user.id))


# ---------------------------------------------------------------------------
# UserService tests
# ---------------------------------------------------------------------------

class TestUserService:
    def test_create_user(self, user_svc):
        u = user_svc.create(UserCreateRequest(username="bob", email="bob@test.com"))
        assert u.username == "bob"
        assert u.id is not None

    def test_duplicate_username_raises(self, user_svc):
        user_svc.create(UserCreateRequest(username="bob", email="bob@test.com"))
        with pytest.raises(ValidationError, match="already taken"):
            user_svc.create(UserCreateRequest(username="bob", email="bob2@test.com"))

    def test_get_user(self, user_svc, user):
        fetched = user_svc.get(user.id)
        assert fetched.id == user.id

    def test_get_nonexistent_raises(self, user_svc):
        with pytest.raises(NotFoundError):
            user_svc.get("nonexistent-id")

    def test_deactivate_user(self, user_svc, user):
        deactivated = user_svc.deactivate(user.id)
        assert deactivated.is_active is False

    def test_list_active_excludes_inactive(self, user_svc, user):
        user_svc.deactivate(user.id)
        assert len(user_svc.list_active()) == 0


# ---------------------------------------------------------------------------
# TaskService tests
# ---------------------------------------------------------------------------

class TestTaskService:
    def test_create_task(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="Write tests"))
        assert t.title == "Write tests"
        assert t.status == TaskStatus.TODO

    def test_create_task_with_assignee(self, task_svc, user):
        t = task_svc.create(TaskCreateRequest(
            title="Deploy app", assignee_id=user.id
        ))
        assert t.assignee_id == user.id

    def test_create_task_bad_assignee_raises(self, task_svc):
        with pytest.raises(NotFoundError, match="Assignee"):
            task_svc.create(TaskCreateRequest(title="T", assignee_id="ghost"))

    def test_create_task_registers_in_project(self, task_svc, project_svc, project):
        t = task_svc.create(TaskCreateRequest(title="T", project_id=project.id))
        updated_project = project_svc.get(project.id)
        assert t.id in updated_project.task_ids

    def test_create_task_project_not_found_raises(self, task_svc):
        with pytest.raises(NotFoundError, match="Project"):
            task_svc.create(TaskCreateRequest(title="T", project_id="ghost"))

    def test_project_capacity_enforced(self, task_svc, project_svc, user):
        proj = project_svc.create(ProjectCreateRequest(
            name="Tiny", owner_id=user.id, max_tasks=2
        ))
        task_svc.create(TaskCreateRequest(title="T1", project_id=proj.id))
        task_svc.create(TaskCreateRequest(title="T2", project_id=proj.id))
        with pytest.raises(CapacityError):
            task_svc.create(TaskCreateRequest(title="T3", project_id=proj.id))

    def test_get_task(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="X"))
        assert task_svc.get(t.id).id == t.id

    def test_get_nonexistent_raises(self, task_svc):
        with pytest.raises(NotFoundError):
            task_svc.get("ghost")

    def test_update_title(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="Old"))
        updated = task_svc.update(t.id, TaskUpdateRequest(title="New"))
        assert updated.title == "New"

    def test_update_empty_title_raises(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="T"))
        with pytest.raises(ValidationError, match="cannot be empty"):
            task_svc.update(t.id, TaskUpdateRequest(title="   "))

    def test_update_status(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="T"))
        updated = task_svc.update(t.id, TaskUpdateRequest(status=TaskStatus.IN_PROGRESS))
        assert updated.status == TaskStatus.IN_PROGRESS

    def test_delete_task(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="Delete me"))
        assert task_svc.delete(t.id) is True
        with pytest.raises(NotFoundError):
            task_svc.get(t.id)

    def test_delete_removes_from_project(self, task_svc, project_svc, project):
        t = task_svc.create(TaskCreateRequest(title="T", project_id=project.id))
        task_svc.delete(t.id)
        updated_project = project_svc.get(project.id)
        assert t.id not in updated_project.task_ids

    def test_valid_status_transition(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="T"))
        t = task_svc.transition_status(t.id, TaskStatus.IN_PROGRESS)
        assert t.status == TaskStatus.IN_PROGRESS
        t = task_svc.transition_status(t.id, TaskStatus.REVIEW)
        assert t.status == TaskStatus.REVIEW
        t = task_svc.transition_status(t.id, TaskStatus.DONE)
        assert t.status == TaskStatus.DONE

    def test_invalid_status_transition_raises(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="T"))
        with pytest.raises(ValidationError, match="Cannot transition"):
            task_svc.transition_status(t.id, TaskStatus.DONE)

    def test_filter_by_status(self, task_svc):
        task_svc.create(TaskCreateRequest(title="T1"))
        t2 = task_svc.create(TaskCreateRequest(title="T2"))
        task_svc.update(t2.id, TaskUpdateRequest(status=TaskStatus.IN_PROGRESS))
        results = task_svc.filter(status=TaskStatus.IN_PROGRESS)
        assert len(results) == 1
        assert results[0].id == t2.id

    def test_filter_by_priority(self, task_svc):
        task_svc.create(TaskCreateRequest(title="Low", priority=Priority.LOW))
        task_svc.create(TaskCreateRequest(title="High", priority=Priority.HIGH))
        results = task_svc.filter(priority=Priority.HIGH)
        assert len(results) == 1
        assert results[0].title == "High"

    def test_filter_by_tag(self, task_svc):
        task_svc.create(TaskCreateRequest(title="T1", tags=["backend"]))
        task_svc.create(TaskCreateRequest(title="T2", tags=["frontend"]))
        results = task_svc.filter(tag="backend")
        assert len(results) == 1
        assert results[0].title == "T1"

    def test_bulk_assign(self, task_svc, user):
        t1 = task_svc.create(TaskCreateRequest(title="T1"))
        t2 = task_svc.create(TaskCreateRequest(title="T2"))
        results = task_svc.bulk_assign([t1.id, t2.id], user.id)
        assert all(t.assignee_id == user.id for t in results)

    def test_bulk_assign_bad_user_raises(self, task_svc):
        t = task_svc.create(TaskCreateRequest(title="T"))
        with pytest.raises(NotFoundError, match="Assignee"):
            task_svc.bulk_assign([t.id], "ghost")

    def test_statistics(self, task_svc):
        task_svc.create(TaskCreateRequest(title="T1"))
        t2 = task_svc.create(TaskCreateRequest(title="T2"))
        task_svc.update(t2.id, TaskUpdateRequest(status=TaskStatus.IN_PROGRESS))
        task_svc.transition_status(t2.id, TaskStatus.REVIEW)
        task_svc.transition_status(t2.id, TaskStatus.DONE)
        stats = task_svc.statistics()
        assert stats["total"] == 2
        assert stats["by_status"]["done"] == 1
        assert stats["completion_rate"] == 50.0


# ---------------------------------------------------------------------------
# ProjectService tests
# ---------------------------------------------------------------------------

class TestProjectService:
    def test_create_project(self, project_svc, user):
        p = project_svc.create(ProjectCreateRequest(name="Beta", owner_id=user.id))
        assert p.name == "Beta"
        assert p.owner_id == user.id

    def test_create_project_invalid_owner_raises(self, project_svc):
        with pytest.raises(NotFoundError, match="Owner"):
            project_svc.create(ProjectCreateRequest(name="P", owner_id="ghost"))

    def test_get_project(self, project_svc, project):
        fetched = project_svc.get(project.id)
        assert fetched.id == project.id

    def test_get_nonexistent_raises(self, project_svc):
        with pytest.raises(NotFoundError):
            project_svc.get("ghost")

    def test_add_member(self, project_svc, user_svc, project):
        new_user = user_svc.create(UserCreateRequest(username="bob", email="bob@t.com"))
        updated = project_svc.add_member(project.id, new_user.id)
        assert new_user.id in updated.member_ids

    def test_add_member_idempotent(self, project_svc, user_svc, project):
        new_user = user_svc.create(UserCreateRequest(username="bob", email="bob@t.com"))
        project_svc.add_member(project.id, new_user.id)
        updated = project_svc.add_member(project.id, new_user.id)
        assert updated.member_ids.count(new_user.id) == 1

    def test_remove_member(self, project_svc, user_svc, project):
        new_user = user_svc.create(UserCreateRequest(username="bob", email="bob@t.com"))
        project_svc.add_member(project.id, new_user.id)
        updated = project_svc.remove_member(project.id, new_user.id)
        assert new_user.id not in updated.member_ids

    def test_remove_owner_raises(self, project_svc, project, user):
        with pytest.raises(ValidationError, match="owner"):
            project_svc.remove_member(project.id, user.id)

    def test_add_nonexistent_member_raises(self, project_svc, project):
        with pytest.raises(NotFoundError, match="User"):
            project_svc.add_member(project.id, "ghost")

    def test_archive_project(self, project_svc, project):
        archived = project_svc.archive(project.id)
        assert archived.is_active is False
