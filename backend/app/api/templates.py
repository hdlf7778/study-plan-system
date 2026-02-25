from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import TimeTemplate, Student, StudentTimeSlot
from ..schemas import TimeTemplateCreate, TimeTemplateUpdate
from ..schemas.template import TimeTemplate as TimeTemplateSchema
from ..auth import get_current_user

router = APIRouter(prefix="/time-templates", tags=["templates"])


@router.get("", response_model=List[TimeTemplateSchema])
def get_templates(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get time templates"""
    templates = db.query(TimeTemplate).offset(skip).limit(limit).all()
    return templates


@router.post("", response_model=TimeTemplateSchema)
def create_template(
    template: TimeTemplateCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create time template"""
    db_template = TimeTemplate(**template.model_dump())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template


@router.get("/{template_id}", response_model=TimeTemplateSchema)
def get_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get template detail"""
    template = db.query(TimeTemplate).filter(TimeTemplate.id == template_id).first()
    if not template:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.put("/{template_id}", response_model=TimeTemplateSchema)
def update_template(
    template_id: int,
    template: TimeTemplateUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update template"""
    db_template = db.query(TimeTemplate).filter(TimeTemplate.id == template_id).first()
    if not db_template:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=404, detail="Template not found")

    update_data = template.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_template, key, value)

    db.commit()
    db.refresh(db_template)
    return db_template


@router.delete("/{template_id}")
def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete template"""
    db_template = db.query(TimeTemplate).filter(TimeTemplate.id == template_id).first()
    if not db_template:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=404, detail="Template not found")

    db.delete(db_template)
    db.commit()
    return {"message": "Template deleted"}


@router.post("/apply/{student_id}/{template_id}")
def apply_template_to_student(
    student_id: int,
    template_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Apply time template to student"""
    from fastapi import HTTPException, status
    from ..models import StudentTimeSlot
    import json

    student = db.query(StudentTimeSlot).filter(StudentTimeSlot.student_id == student_id).first()
    template = db.query(TimeTemplate).filter(TimeTemplate.id == template_id).first()

    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Delete existing slots
    db.query(StudentTimeSlot).filter(StudentTimeSlot.student_id == student_id).delete()

    # Apply template slots
    if template.time_slots:
        try:
            slots_data = json.loads(template.time_slots)
            for slot_data in slots_data:
                db_slot = StudentTimeSlot(student_id=student_id, **slot_data)
                db.add(db_slot)
        except:
            pass

    db.commit()
    return {"message": "Template applied"}
