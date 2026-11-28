from fastapi import APIRouter, HTTPException, status

from app.deps import (
    CurrentUserEntity,
    MemberRepoDep,
    ProjectMemberDep,
    TaskContextDep,
    TaskRepoDep,
    UserRepoDep,
)
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(tags=["Задачи"])


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    data: TaskCreate,
    project: ProjectMemberDep,
    current_user: CurrentUserEntity,
    repo: TaskRepoDep,
    member_repo: MemberRepoDep,
    user_repo: UserRepoDep,
):
    if data.assignee_id is not None:
        if user_repo.get_by_id(data.assignee_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        if member_repo.get(project.id, data.assignee_id) is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Исполнитель должен быть участником проекта",
            )
    return repo.create(
        project_id=project.id,
        creator_id=current_user.id,
        data=data,
    )


@router.get("/projects/{project_id}/tasks", response_model=list[TaskOut])
def list_project_tasks(
    project: ProjectMemberDep,
    repo: TaskRepoDep,
):
    return repo.list_by_project(project.id)


@router.get("/tasks", response_model=list[TaskOut])
def list_my_tasks(
    current_user: CurrentUserEntity,
    repo: TaskRepoDep,
):
    return repo.list_for_user(current_user.id)


@router.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(ctx: TaskContextDep):
    return ctx.task


@router.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(
    data: TaskUpdate,
    ctx: TaskContextDep,
    repo: TaskRepoDep,
    member_repo: MemberRepoDep,
    user_repo: UserRepoDep,
):
    payload = data.model_dump(exclude_unset=True)
    if "assignee_id" in payload and payload["assignee_id"] is not None:
        assignee_id = payload["assignee_id"]
        if user_repo.get_by_id(assignee_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден",
            )
        if member_repo.get(ctx.project.id, assignee_id) is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Исполнитель должен быть участником проекта",
            )
    return repo.update(ctx.task, payload)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    ctx: TaskContextDep,
    current_user: CurrentUserEntity,
    repo: TaskRepoDep,
):
    if ctx.project.owner_id != current_user.id and ctx.task.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Удалить задачу может владелец проекта или создатель задачи",
        )
    repo.delete(ctx.task)
    return None