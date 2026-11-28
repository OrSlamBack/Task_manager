from fastapi import APIRouter, HTTPException, Query

from app.deps import CurrentUserEntity, UserRepoDep
from app.schemas.user import UserOut

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: CurrentUserEntity):
    return current_user


@router.get("", response_model=list[UserOut])
def search_users(
    current_user: CurrentUserEntity,
    repo: UserRepoDep,
    q: str = Query(min_length=2, description="Подстрока username"),
):
    return repo.search_by_username(q)