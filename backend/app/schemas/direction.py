from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DirectionBase(BaseModel):
    name: str
    description: Optional[str] = None


class DirectionCreate(DirectionBase):
    pass


class DirectionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class Direction(DirectionBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
