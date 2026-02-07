from fastapi import APIRouter
from backend.src.api import tasks, auth

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(tasks.router, prefix="/users/{user_id}/tasks", tags=["tasks"])
