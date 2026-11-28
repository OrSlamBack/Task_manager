from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ProjectMember, User


class ProjectMemberRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, project_id: int, user_id: int) -> ProjectMember | None:
        stmt = select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        return self.db.scalars(stmt).first()

    def list_users(self, project_id: int) -> list[User]:
        stmt = (
            select(User)
            .join(ProjectMember, ProjectMember.user_id == User.id)
            .where(ProjectMember.project_id == project_id)
            .order_by(ProjectMember.joined_at)
        )
        return list(self.db.scalars(stmt).all())

    def add(self, project_id: int, user_id: int) -> ProjectMember:
        member = ProjectMember(project_id=project_id, user_id=user_id)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    def remove(self, member: ProjectMember) -> None:
        self.db.delete(member)
        self.db.commit()