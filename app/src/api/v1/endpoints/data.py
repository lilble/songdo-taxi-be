from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from enum import Enum


class LocationEnum(str, Enum):
    청라 = "청라국제도시역"
    인천대 = "인천대입구역"
    인천터미널 = "인천터미널역"
    송도6 = "송도6공구"
    광명 = "광명역"


router = APIRouter()


@router.get("/location")
def location():
    locations = {e.name: e.value for e in LocationEnum}
    return locations
