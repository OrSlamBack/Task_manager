from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pwdlib import PasswordHash

from app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_DAYS

# Создаем объект для хэширования. 
# recommended() автоматически выбирает лучший алгоритм (argon2)
password_hash = PasswordHash.recommended()

def get_password_hash(password: str) -> str:
    """Превращает пароль в хэш"""
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет, подходит ли введенный пароль к хэшу"""
    return password_hash.verify(plain_password, hashed_password)

# Создание токена
def create_access_token(user_id: int) -> str:
    # Вычисляем дату истечения (через 30 дней)
    expire = datetime.now(timezone.utc) + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    
    # Данные, которые мы зашиваем в токен (payload)
    payload = {
        "sub": str(user_id), # "sub" (subject) — стандартное поле для ID пользователя
        "exp": expire        # "exp" — стандартное поле времени истечения
    }
    
    # Генерируем и подписываем токен
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# Эта схема будет искать токен в заголовке Authorization: Bearer <токен>
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

#Проверка токена
def get_current_user_id(token: Annotated[str, Depends(oauth2_scheme)]) -> int:
    """
    Расшифровывает токен и возвращает ID пользователя.
    Если токен неверный или протух — возвращает 401.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Расшифровываем токен
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Достаем ID (мы клали его в поле "sub")
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
            
        return int(user_id)
        
    except JWTError:
        raise credentials_exception

# Аннотация для удобства (как SessionDep)
CurrentUser = Annotated[int, Depends(get_current_user_id)]