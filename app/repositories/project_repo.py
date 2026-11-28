from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, ProjectMember

from app.schemas.project import ProjectCreate


class ProjectRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, project_id: int) -> Project | None:
        return self.db.get(Project, project_id)

    def get_by_id_and_owner(self, project_id: int, owner_id: int) -> Project | None:
        stmt = select(Project).where(
            Project.id == project_id,
            Project.owner_id == owner_id,
        )
        return self.db.scalars(stmt).first()

    def list_by_owner(self, owner_id: int) -> list[Project]:
        stmt = (
            select(Project)
            .where(Project.owner_id == owner_id)
            .order_by(Project.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def list_by_member(self, user_id: int) -> list[Project]:
        stmt = (
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(ProjectMember.user_id == user_id)
            .order_by(Project.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def create(self, owner_id: int, data: ProjectCreate) -> Project:
        project = Project(
            name=data.name,
            description=data.description,
            owner_id=owner_id,
        )
        self.db.add(project)
        self.db.flush()  # чтобы project.id появился, но без commit
        self.db.add(ProjectMember(project_id=project.id, user_id=owner_id))
        self.db.commit()
        self.db.refresh(project)
        return project

    def update(self, project: Project, data: dict) -> Project:
        for field, value in data.items():
            setattr(project, field, value)
        self.db.commit()
        self.db.refresh(project)
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)
        self.db.commit()