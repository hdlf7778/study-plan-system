from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..models.course import CourseType
from .direction import Direction as DirectionSchema


class CourseBase(BaseModel):
    title: str
    type: CourseType
    direction_id: Optional[int] = None
    duration: int = 60
    description: Optional[str] = None
    is_required: int = 1


class CourseCreate(CourseBase):
    live_time: Optional[datetime] = None


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    type: Optional[CourseType] = None
    direction_id: Optional[int] = None
    duration: Optional[int] = None
    live_time: Optional[datetime] = None
    description: Optional[str] = None
    is_required: Optional[int] = None


class Course(CourseBase):
    id: int
    live_time: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    direction: Optional[DirectionSchema] = None

    class Config:
        from_attributes = True


class CourseImportItem(BaseModel):
    title: str
    type: str
    direction: str
    duration: int
    live_time: Optional[str] = None
    description: Optional[str] = None
