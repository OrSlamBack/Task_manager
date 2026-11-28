from fastapi import APIRouter, status

from app.deps import (
    CurrentUserEntity,
    MemberRepoDep,
    ProjectMemberDep,
    ProjectOwnerDep,
    ProjectRepoDep, 
)
from app.schemas.project import ProjectCreate, ProjectDetail, ProjectOut, ProjectUpdate
from app.schemas.user import UserOut

router = APIRouter(prefix="/projects", tags=["Проекты"])


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    data: ProjectCreate,
    current_user: CurrentUserEntity,
    repo: ProjectRepoDep,
):
    return repo.create(owner_id=current_user.id, data=data)


@router.get("", response_model=list[ProjectOut])
def list_projects(
    current_user: CurrentUserEntity,
    repo: ProjectRepoDep,
):
    return repo.list_by_member(current_user.id)


@router.get("/{project_id}", response_model=ProjectDetail)
def get_project(
    project: ProjectMemberDep,
    member_repo: MemberRepoDep,
):
    users = member_repo.list_users(project.id)
    return ProjectDetail(
        id=project.id,
        name=project.name,
        description=project.description,
        owner_id=project.owner_id,
        created_at=project.created_at,
        owner=UserOut.model_validate(project.owner),
        members=[UserOut.model_validate(u) for u in users],
    )


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    data: ProjectUpdate,
    project: ProjectOwnerDep,
    repo: ProjectRepoDep,
):
    payload = data.model_dump(exclude_unset=True)
    return repo.update(project, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project: ProjectOwnerDep,
    repo: ProjectRepoDep,
):
    repo.delete(project)
    return None