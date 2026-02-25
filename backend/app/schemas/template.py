from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TimeTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    time_slots: Optional[str] = None


class TimeTemplateCreate(TimeTemplateBase):
    pass


class TimeTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    time_slots: Optional[str] = None


class TimeTemplate(TimeTemplateBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
