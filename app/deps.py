from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser
from app.database import SessionDep
from app.models import User, Task, Project, ProjectMember

from app.repositories.project_repo import ProjectRepository
from app.repositories.user_repo import UserRepository
from app.repositories.member_repo import ProjectMemberRepository

from dataclasses import dataclass

from app.repositories.task_repo import TaskRepository


def get_current_user(user_id: CurrentUser, db: SessionDep) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Пользователь не найден",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUserEntity = Annotated[User, Depends(get_current_user)]


def get_user_repo(db: SessionDep) -> UserRepository:
    return UserRepository(db)


UserRepoDep = Annotated[UserRepository, Depends(get_user_repo)]


def get_project_repo(db: SessionDep) -> ProjectRepository:
    return ProjectRepository(db)


ProjectRepoDep = Annotated[ProjectRepository, Depends(get_project_repo)]


def get_my_project_or_404(
    project_id: int,
    current_user: CurrentUserEntity,
    repo: ProjectRepoDep,
) -> Project:
    project = repo.get_by_id_and_owner(project_id, current_user.id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден",
        )
    return project


MyProjectDep = Annotated[Project, Depends(get_my_project_or_404)]

def get_member_repo(db: SessionDep) -> ProjectMemberRepository:
    return ProjectMemberRepository(db)


MemberRepoDep = Annotated[ProjectMemberRepository, Depends(get_member_repo)]

def get_project_or_404(
    project_id: int,
    current_user: CurrentUserEntity,
    repo: ProjectRepoDep,
    member_repo: MemberRepoDep,
) -> Project:
    project = repo.get_by_id(project_id)
    if project is None:
        raise HTTPException(404, "Проект не найден")
    # owner всегда в members, но проверим явно — на случай рассинхрона
    if member_repo.get(project_id, current_user.id) is None:
        raise HTTPException(404, "Проект не найден")
    return project


ProjectMemberDep = Annotated[Project, Depends(get_project_or_404)]

def get_project_owner_or_403(
    project_id: int,
    current_user: CurrentUserEntity,
    repo: ProjectRepoDep,
    member_repo: MemberRepoDep,
) -> Project:
    project = repo.get_by_id(project_id)
    if project is None:
        raise HTTPException(404, "Проект не найден")
    if member_repo.get(project_id, current_user.id) is None:
        raise HTTPException(404, "Проект не найден")
    if project.owner_id != current_user.id:
        raise HTTPException(403, "Только владелец может это сделать")
    return project


ProjectOwnerDep = Annotated[Project, Depends(get_project_owner_or_403)]

def get_task_repo(db: SessionDep) -> TaskRepository:
    return TaskRepository(db)


TaskRepoDep = Annotated[TaskRepository, Depends(get_task_repo)]


@dataclass
class TaskContext:
    task: Task
    project: Project


def get_task_or_404(
    task_id: int,
    current_user: CurrentUserEntity,
    task_repo: TaskRepoDep,
    project_repo: ProjectRepoDep,
    member_repo: MemberRepoDep,
) -> TaskContext:
    task = task_repo.get_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена",
        )
    project = project_repo.get_by_id(task.project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена",
        )
    if member_repo.get(project.id, current_user.id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена",
        )
    return TaskContext(task=task, project=project)


TaskContextDep = Annotated[TaskContext, Depends(get_task_or_404)]

