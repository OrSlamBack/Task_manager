from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import User
from app.schemas.user import UserRegister
from app.core.security import get_password_hash

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_username(self, username: str) -> User | None:
        stmt = select(User).where(User.username == username)
        return self.db.scalars(stmt).first()

    def create_user(self, data: UserRegister) -> User:
        hashed_pwd = get_password_hash(data.password)
        
        new_user = User(
            username=data.username,
            hashed_password=hashed_pwd
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user

    def search_by_username(self, query: str) -> list[User]:
        stmt = select(User).where(User.username.ilike(f"%{query}%")).limit(20)
        return list(self.db.scalars(stmt).all())