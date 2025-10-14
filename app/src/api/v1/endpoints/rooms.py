from enum import Enum
from typing import List

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.auth import get_current_user_strict
from src.crud.rooms import RoomService


class StatusEnum(str, Enum):
    OPEN = "open"
    FULL = "full"
    CLOSED = "closed"


router = APIRouter()


class RoomCreate(BaseModel):
    title: str = Field(..., description="방 이름")
    from_loc: str = Field(..., description="출발지")
    to_loc: str = Field(..., description="도착지")
    date: str = Field(..., description="날짜")
    from_hour: str = Field(..., description="출발시각 - From Hour")
    from_minute: str = Field(..., description="출발시각 - From Minute")
    to_hour: str = Field(..., description="출발시각 - To Hour")
    to_minute: str = Field(..., description="출발시각 - To Minute")


class RoomsResponse(BaseModel):
    public_ref: str = Field(..., description="방 Ref")
    owner_id: str = Field(..., description="방 개설한 유저 ID")
    title: str = Field(..., description="방 이름")
    from_loc: str = Field(..., description="출발지")
    to_loc: str = Field(..., description="도착지")
    status: str = Field(..., description="도착지")
    time_from: str = Field(..., description="출발시각 - From")
    time_to: str = Field(..., description="출발시각 - To")


@router.get(path="/{room_id}")
async def get_room_by_id(db: AsyncSession = Depends(get_db)):
    # TODO
    return


@router.get(path="/", response_model=List[RoomsResponse])
async def get_rooms(db: AsyncSession = Depends(get_db)):
    room_service = RoomService(db)
    resp = await room_service.fetch_rooms()
    return resp.data


@router.post(path="/create")
async def create_room(
    payload: RoomCreate,
    current_user=Depends(get_current_user_strict),
    db: AsyncSession = Depends(get_db),
):
    room_service = RoomService(db)
    resp = await room_service.insert_room(
        owner_id=current_user.user.id, data=payload, status=StatusEnum.OPEN
    )
    print(resp)
    return resp
