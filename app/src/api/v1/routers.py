from fastapi import APIRouter

from src.api.v1.endpoints import users, rooms, data

api_router = APIRouter()


@api_router.get("/health-check", tags=["health"])
async def health_check():
    return {"status": "ok", "message": "Service is running!"}


api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(rooms.router, prefix="/rooms", tags=["rooms"])
api_router.include_router(data.router, prefix="/data", tags=["data"])
