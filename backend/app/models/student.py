from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base

student_directions = Table(
    'student_directions',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('students.id'), primary_key=True),
    Column('direction_id', Integer, ForeignKey('directions.id'), primary_key=True)
)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    grade = Column(String(20))
    phone = Column(String(20))
    email = Column(String(100))
    notes = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    directions = relationship("Direction", secondary=student_directions, backref="students")
    time_slots = relationship("StudentTimeSlot", back_populates="student", cascade="all, delete-orphan")


class StudentTimeSlot(Base):
    __tablename__ = "student_time_slots"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 0-6 (Mon-Sun)
    start_time = Column(String(10), nullable=False)  # HH:mm
    end_time = Column(String(10), nullable=False)    # HH:mm
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    student = relationship("Student", back_populates="time_slots")
