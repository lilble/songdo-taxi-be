import uuid
from datetime import datetime
from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
import ulid

from src.core.database import supabase
from src.models.room import Room


def to_naive_kst(date_str: str, hour_str: str, minute_str: str) -> str:
    y, m, d = map(int, date_str.split("-"))  # "YYYY-MM-DD" → 연/월/일 정수 분해
    h = int(hour_str)  # "12" → 12 정수 변환
    mi = int(minute_str)  # "30" → 30 정수 변환

    if not (0 <= h <= 23 and 0 <= mi <= 59):  # 시·분 유효 범위 확인
        raise ValueError(
            "시간(0~23) 또는 분(0~59)이 올바르지 않습니다."
        )  # 범위 밖이면 예외

    # 형식 검증(옵션): 잘못된 날짜(예: 2025-02-30) 미리 걸러내기
    datetime(y, m, d, h, mi)  # 유효하지 않으면 ValueError 발생

    return f"{y:04d}-{m:02d}-{d:02d} {h:02d}:{mi:02d}:00"


class RoomService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def fetch_rooms(self):
        try:
            response = supabase.table("rooms").select("*").execute()
        except Exception as e:
            raise
        return response

    async def insert_room(self, owner_id, data, status):
        room = {
            "id": str(uuid.uuid4()),
            "public_ref": f"uref_{ulid.new()}",
            "owner_id": owner_id,
            "title": data.title,
            "from_loc": data.from_loc,
            "to_loc": data.to_loc,
            "time_from": to_naive_kst(data.date, data.from_hour, data.from_minute),
            "time_to": to_naive_kst(data.date, data.to_hour, data.to_minute),
            "status": status,
        }
        try:
            response = supabase.table("rooms").insert(room).execute()
            return response
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"supabase insert failed: {e}")
