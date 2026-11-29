from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine
from app.models.base import Base
from app.routers.auth import router as auth_router
from app.routers.projects import router as projects_router
from app.routers.members import router as members_router
from app.routers.tasks import router as tasks_router
from app.routers.users import router as users_router

from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Task Manager API",
    description="API для управления проектами и задачами",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(members_router)
app.include_router(tasks_router)
app.include_router(users_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://task-manager-frontend-yandex-1957720767-dybu.onreza.app"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "message": "Добро пожаловать в Task Manager API!"}