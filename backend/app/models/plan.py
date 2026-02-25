from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    week_start = Column(DateTime(timezone=True), nullable=False)
    week_end = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(20), default="draft")  # draft, published, completed
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    student = relationship("Student", backref="study_plans")
    items = relationship("PlanItem", back_populates="plan", cascade="all, delete-orphan")


class PlanItem(Base):
    __tablename__ = "plan_items"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"))
    day_of_week = Column(Integer, nullable=False)  # 0-6 (Mon-Sun)
    start_time = Column(String(10), nullable=False)  # HH:mm
    end_time = Column(String(10), nullable=False)    # HH:mm
    title = Column(String(200), nullable=False)
    description = Column(String(1000))
    is_fixed = Column(Integer, default=0)  # 1 if it's a fixed live course
    order_index = Column(Integer, default=0)

    plan = relationship("StudyPlan", back_populates="items")
    course = relationship("Course", back_populates="plan_items")
