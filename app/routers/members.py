from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.deps import (
    MemberRepoDep,
    ProjectMemberDep,
    ProjectOwnerDep,
    UserRepoDep,
)
from app.schemas.user import UserOut

router = APIRouter(
    prefix="/projects/{project_id}/members",
    tags=["Участники"],
)


class MemberAdd(BaseModel):
    user_id: int


@router.get("", response_model=list[UserOut])
def list_members(
    project: ProjectMemberDep,
    member_repo: MemberRepoDep,
):
    return member_repo.list_users(project.id)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def add_member(
    data: MemberAdd,
    project: ProjectOwnerDep,
    member_repo: MemberRepoDep,
    user_repo: UserRepoDep,
):
    user = user_repo.get_by_id(data.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        )
    if member_repo.get(project.id, data.user_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь уже в проекте",
        )
    member_repo.add(project.id, data.user_id)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    user_id: int,
    project: ProjectOwnerDep,
    member_repo: MemberRepoDep,
):
    if user_id == project.owner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Владелец не может удалить себя из проекта",
        )
    member = member_repo.get(project.id, user_id)
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не является участником проекта",
        )
    member_repo.remove(member)
    return None