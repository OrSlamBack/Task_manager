from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import ProjectMember, Task
from app.schemas.task import TaskCreate


class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def _with_relations(self, stmt):
        return stmt.options(
            joinedload(Task.assignee),
            joinedload(Task.creator),
        )

    def get_by_id(self, task_id: int) -> Task | None:
        stmt = self._with_relations(select(Task).where(Task.id == task_id))
        return self.db.scalars(stmt).first()

    def list_by_project(self, project_id: int) -> list[Task]:
        stmt = self._with_relations(
            select(Task)
            .where(Task.project_id == project_id)
            .order_by(Task.created_at.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def list_for_user(self, user_id: int) -> list[Task]:
        stmt = self._with_relations(
            select(Task)
            .join(ProjectMember, ProjectMember.project_id == Task.project_id)
            .where(ProjectMember.user_id == user_id)
            .order_by(Task.created_at.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def create(self, project_id: int, creator_id: int, data: TaskCreate) -> Task:
        task = Task(
            project_id=project_id,
            creator_id=creator_id,
            title=data.title,
            description=data.description,
            status=data.status,
            priority=data.priority,
            due_date=data.due_date,
            assignee_id=data.assignee_id,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def update(self, task: Task, data: dict) -> Task:
        for field, value in data.items():
            setattr(task, field, value)
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()