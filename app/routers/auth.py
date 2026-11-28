from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.database import SessionDep
from app.schemas.user import UserRegister, UserOut, Token
from app.repositories.user_repo import UserRepository
from app.core.security import verify_password, create_access_token
from app.core.security import CurrentUser
from app.models import User

router = APIRouter(prefix="/auth", tags=["Аутентификация"])

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserRegister, db: SessionDep):
    repo = UserRepository(db)
    
    # Проверяем, занят ли логин
    existing_user = repo.get_by_username(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Этот логин уже занят"
        )
    
    return repo.create_user(user_data)

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), # <-- Берем из формы
    db: SessionDep = None
):
    repo = UserRepository(db)
    
    # 1. Ищем пользователя по логину (в форме он называется username)
    user = repo.get_by_username(form_data.username)
    
    # 2. Проверяем пароль
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Генерируем и возвращаем токен
    access_token = create_access_token(user_id=user.id)
    return {"access_token": access_token, "token_type": "bearer"}
