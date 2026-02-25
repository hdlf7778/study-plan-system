from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .direction import Direction as DirectionSchema


class StudentTimeSlotBase(BaseModel):
    day_of_week: int  # 0-6 (Mon-Sun)
    start_time: str  # HH:mm
    end_time: str    # HH:mm


class StudentTimeSlotCreate(StudentTimeSlotBase):
    pass


class StudentTimeSlot(StudentTimeSlotBase):
    id: int
    student_id: int

    class Config:
        from_attributes = True


class StudentBase(BaseModel):
    name: str
    grade: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None


class StudentCreate(StudentBase):
    direction_ids: Optional[List[int]] = []


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    grade: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None
    direction_ids: Optional[List[int]] = None


class Student(StudentBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    directions: Optional[List[DirectionSchema]] = []
    time_slots: Optional[List[StudentTimeSlot]] = []

    class Config:
        from_attributes = True


class StudentList(StudentBase):
    id: int
    created_at: datetime
    direction_count: int = 0

    class Config:
        from_attributes = True
