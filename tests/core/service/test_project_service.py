"""Unified unit tests for Project use cases."""

from uuid import uuid4
from unittest.mock import Mock
import pytest

from core.domain.project_domain import Project
from core.services.project.create_project_core import CreateProject
from core.services.project.update_project_core import UpdateProject
from core.services.project.delete_project_core import DeleteProject
from core.services.project.get_project_info_core import GetProjectInfo
from core.services.project.list_projects_core import ListProjects
from core.ports.role_checker import RoleChecker
from core.ports.project_repo import ProjectRepository

def make_project(title="Test", owner_id=None):
    return Project(
        project_id=uuid4(),
        title=title,
        owner_id=owner_id or uuid4(),
    )


def test_create_project_success():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = CreateProject(repo=repo, role_checker=role_checker)

    project_id = uuid4()
    owner_id = uuid4()
    repo.add.return_value = make_project(title="New", owner_id=owner_id)

    result = use_case.execute(project_id=project_id, title="New", owner_id=owner_id)

    role_checker.assert_owner.assert_not_called()

    repo.add.assert_called_once()
    assert result.title == "New"
    assert result.owner_id == owner_id


def test_update_project_metadata_success():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = UpdateProject(repo=repo, role_checker=role_checker)

    project_id = uuid4()
    editor_id = uuid4()
    project = make_project(title="Old", owner_id=editor_id)
    repo.get_by_id.return_value = project
    repo.update.return_value = project

    result = use_case.execute(project_id, editor_id, title="New", description="Updated")

    role_checker.assert_can_edit.assert_called_once_with(editor_id, project_id)
    repo.update.assert_called_once()
    assert result.title == "New"
    assert result.description == "Updated"


def test_soft_delete_project_success():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = DeleteProject(repo=repo, role_checker=role_checker)

    project_id = uuid4()
    editor_id = uuid4()
    project = make_project(owner_id=editor_id)
    repo.get_by_id.return_value = project
    repo.update.return_value = project

    result = use_case.execute(project_id, editor_id)

    role_checker.assert_owner.assert_called_once_with(editor_id, project_id)  # ✅ corregido
    repo.get_by_id.assert_called_once_with(project_id)
    repo.update.assert_called_once_with(project)
    assert result.deleted_at is not None
    assert result.updated_by == editor_id


def test_get_project_info_success():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = GetProjectInfo(repo=repo, role_checker=role_checker)

    project_id = uuid4()
    viewer_id = uuid4()
    project = make_project(title="Visible", owner_id=viewer_id)
    repo.get_by_id.return_value = project

    result = use_case.execute(project_id, viewer_id)

    role_checker.assert_can_view.assert_called_once_with(viewer_id, project_id)
    assert result.title == "Visible"


def test_list_projects_by_user():
    repo = Mock(spec=ProjectRepository)
    use_case = ListProjects(repo=repo)

    user_id = uuid4()
    repo.list_by_user.return_value = [
        make_project(title="A", owner_id=user_id),
        make_project(title="B", owner_id=user_id),
    ]

    results = use_case.execute(user_id)

    repo.list_by_user.assert_called_once_with(user_id)
    assert len(results) == 2
    assert results[0].title == "A"
    assert results[1].title == "B"

def test_update_project_not_found():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = UpdateProject(repo=repo, role_checker=role_checker)

    repo.get_by_id.return_value = None

    with pytest.raises(ValueError, match="Project not found."):
        use_case.execute(uuid4(), uuid4(), title="New")

def test_update_project_no_fields():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = UpdateProject(repo=repo, role_checker=role_checker)

    project = make_project()
    repo.get_by_id.return_value = project
    repo.update.return_value = project

    result = use_case.execute(project.project_id, project.owner_id)

    assert result.title == project.title
    assert result.description == project.description

def test_delete_project_not_found():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = DeleteProject(repo=repo, role_checker=role_checker)

    repo.get_by_id.return_value = None

    with pytest.raises(ValueError, match="Project not found."):
        use_case.execute(uuid4(), uuid4())

def test_get_project_info_not_found():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = GetProjectInfo(repo=repo, role_checker=role_checker)

    repo.get_by_id.return_value = None

    with pytest.raises(ValueError, match="Project not found."):
        use_case.execute(uuid4(), uuid4())

def test_update_project_all_fields():
    repo = Mock(spec=ProjectRepository)
    role_checker = Mock(spec=RoleChecker)
    use_case = UpdateProject(repo=repo, role_checker=role_checker)

    project_id = uuid4()
    editor_id = uuid4()
    project = make_project(owner_id=editor_id)
    repo.get_by_id.return_value = project
    repo.update.return_value = project

    result = use_case.execute(
        project_id=project_id,
        editor_id=editor_id,
        title="Updated Title",
        description="Updated Description",
        endpoints={"api": "https://example.com"},
        settings={"theme": "dark"},
        image_url="https://cdn.example.com/image.png",
        phase_id=2,
        license_id=3,
        priority_id=4,
    )

    repo.get_by_id.assert_called_once_with(project_id)
    repo.update.assert_called_once_with(project)
    assert result.title == "Updated Title"
    assert result.description == "Updated Description"
    assert result.endpoints == {"api": "https://example.com"}
    assert result.settings == {"theme": "dark"}
    assert result.image_url == "https://cdn.example.com/image.png"
    assert result.phase_id == 2
    assert result.license_id == 3
    assert result.priority_id == 4
    assert result.updated_by == editor_id
    assert result.updated_at is not None
