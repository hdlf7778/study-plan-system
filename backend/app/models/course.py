from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from ..database import Base


class CourseType(str, enum.Enum):
    LIVE = "live"
    VIDEO = "video"
    HOMEWORK = "homework"
    OTHER = "other"


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    type = Column(Enum(CourseType), nullable=False, default=CourseType.OTHER)
    direction_id = Column(Integer, ForeignKey("directions.id"))
    duration = Column(Integer, default=60)  # in minutes
    live_time = Column(DateTime(timezone=True))
    description = Column(String(1000))
    is_required = Column(Integer, default=1)  # 1 for required, 0 for optional
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    direction = relationship("Direction", backref="courses")
    plan_items = relationship("PlanItem", back_populates="course")
