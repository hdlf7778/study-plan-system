from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


class PlanItemBase(BaseModel):
    day_of_week: int
    start_time: str
    end_time: str
    title: str
    description: Optional[str] = None
    is_fixed: int = 0
    order_index: int = 0


class PlanItemCreate(PlanItemBase):
    course_id: Optional[int] = None


class PlanItem(PlanItemBase):
    id: int
    plan_id: int
    course_id: Optional[int] = None

    class Config:
        from_attributes = True


class StudyPlanBase(BaseModel):
    student_id: int
    week_start: datetime
    week_end: datetime
    notes: Optional[str] = None


class StudyPlanCreate(StudyPlanBase):
    pass


class StudyPlanUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None


class StudyPlan(StudyPlanBase):
    id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    items: List[PlanItem] = []

    class Config:
        from_attributes = True


class PlanGenerateRequest(BaseModel):
    student_id: int
    week_start: date
    auto_fill: bool = True
