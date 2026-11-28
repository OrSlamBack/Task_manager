from pydantic import BaseModel, Field, ConfigDict

class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50, description="Логин")
    password: str = Field(min_length=6, max_length=100, description="Пароль")

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    username: str
    # Пароля нет, отдаем только безопасные данные

class Token(BaseModel):
    access_token: str
    token_type: str