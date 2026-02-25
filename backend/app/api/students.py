from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Student, StudentTimeSlot, Direction
from ..schemas import StudentCreate, StudentUpdate, StudentList, StudentTimeSlotCreate
from ..schemas.student import Student as StudentSchema
from ..auth import get_current_user

router = APIRouter(prefix="/students", tags=["students"])


@router.get("", response_model=List[StudentList])
def get_students(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get student list"""
    students = db.query(Student).offset(skip).limit(limit).all()
    result = []
    for s in students:
        result.append({
            "id": s.id,
            "name": s.name,
            "grade": s.grade,
            "phone": s.phone,
            "email": s.email,
            "created_at": s.created_at,
            "direction_count": len(s.directions)
        })
    return result


@router.post("", response_model=StudentSchema)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create student"""
    db_student = Student(
        name=student.name,
        grade=student.grade,
        phone=student.phone,
        email=student.email,
        notes=student.notes
    )
    db.add(db_student)
    db.flush()

    if student.direction_ids:
        directions = db.query(Direction).filter(Direction.id.in_(student.direction_ids)).all()
        db_student.directions = directions

    db.commit()
    db.refresh(db_student)
    return db_student


@router.get("/{student_id}", response_model=StudentSchema)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get student detail"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.put("/{student_id}", response_model=StudentSchema)
def update_student(
    student_id: int,
    student: StudentUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update student"""
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    update_data = student.model_dump(exclude_unset=True, exclude={"direction_ids"})
    for key, value in update_data.items():
        setattr(db_student, key, value)

    if student.direction_ids is not None:
        directions = db.query(Direction).filter(Direction.id.in_(student.direction_ids)).all()
        db_student.directions = directions

    db.commit()
    db.refresh(db_student)
    return db_student


@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete student"""
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(db_student)
    db.commit()
    return {"message": "Student deleted"}


@router.get("/{student_id}/time-slots")
def get_student_time_slots(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get student time slots"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student.time_slots


@router.post("/{student_id}/time-slots")
def add_student_time_slot(
    student_id: int,
    slot: StudentTimeSlotCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Add time slot for student"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db_slot = StudentTimeSlot(student_id=student_id, **slot.model_dump())
    db.add(db_slot)
    db.commit()
    db.refresh(db_slot)
    return db_slot


@router.put("/{student_id}/time-slots")
def update_student_time_slots(
    student_id: int,
    slots: List[StudentTimeSlotCreate],
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update student time slots (replace all)"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Delete existing slots
    db.query(StudentTimeSlot).filter(StudentTimeSlot.student_id == student_id).delete()

    # Add new slots
    for slot in slots:
        db_slot = StudentTimeSlot(student_id=student_id, **slot.model_dump())
        db.add(db_slot)

    db.commit()
    return {"message": "Time slots updated"}


@router.delete("/{student_id}/time-slots/{slot_id}")
def delete_student_time_slot(
    student_id: int,
    slot_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete student time slot"""
    slot = db.query(StudentTimeSlot).filter(
        StudentTimeSlot.id == slot_id,
        StudentTimeSlot.student_id == student_id
    ).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Time slot not found")

    db.delete(slot)
    db.commit()
    return {"message": "Time slot deleted"}
