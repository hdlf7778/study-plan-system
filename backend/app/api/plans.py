from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime
from io import BytesIO
from typing import List
from urllib.parse import quote
from ..database import get_db
from ..models import Student, StudyPlan, Direction
from ..schemas import StudyPlanCreate, StudyPlanUpdate, PlanGenerateRequest, PlanItemCreate
from ..schemas.plan import StudyPlan as StudyPlanSchema, PlanItem as PlanItemSchema
from ..auth import get_current_user
from ..services.plan_engine import PlanEngine
from ..utils.export_excel import export_plan_to_excel
from ..utils.export_pdf import export_plan_to_pdf

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("", response_model=List[StudyPlanSchema])
def get_plans(
    student_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get study plans"""
    query = db.query(StudyPlan)
    if student_id:
        query = query.filter(StudyPlan.student_id == student_id)
    plans = query.order_by(StudyPlan.created_at.desc()).offset(skip).limit(limit).all()
    return plans


@router.get("/{plan_id}", response_model=StudyPlanSchema)
def get_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get plan detail"""
    plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan


@router.post("/generate", response_model=StudyPlanSchema)
def generate_plan(
    request: PlanGenerateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Generate study plan for student"""
    engine = PlanEngine(db)
    try:
        plan = engine.generate_plan(
            student_id=request.student_id,
            week_start=request.week_start,
            auto_fill=request.auto_fill
        )
        return plan
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{plan_id}", response_model=StudyPlanSchema)
def update_plan(
    plan_id: int,
    plan: StudyPlanUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update plan"""
    db_plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    update_data = plan.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_plan, key, value)

    db.commit()
    db.refresh(db_plan)
    return db_plan


@router.delete("/{plan_id}")
def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete plan"""
    db_plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    db.delete(db_plan)
    db.commit()
    return {"message": "Plan deleted"}


@router.post("/{plan_id}/items", response_model=PlanItemSchema)
def add_plan_item(
    plan_id: int,
    item: PlanItemCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Add item to plan"""
    db_plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    db_item = PlanItem(plan_id=plan_id, **item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.put("/items/{item_id}", response_model=PlanItemSchema)
def update_plan_item(
    item_id: int,
    item: PlanItemCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update plan item"""
    from ..models import PlanItem as PlanItemModel
    db_item = db.query(PlanItemModel).filter(PlanItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Plan item not found")

    update_data = item.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)

    db.commit()
    db.refresh(db_item)
    return db_item


@router.delete("/items/{item_id}")
def delete_plan_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete plan item"""
    from ..models import PlanItem as PlanItemModel
    db_item = db.query(PlanItemModel).filter(PlanItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Plan item not found")

    db.delete(db_item)
    db.commit()
    return {"message": "Plan item deleted"}


@router.get("/{plan_id}/export")
def export_plan(
    plan_id: int,
    format: str = "excel",
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Export plan to Excel or PDF"""
    plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    student = db.query(Student).filter(Student.id == plan.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    plan_dict = {
        "id": plan.id,
        "week_start": plan.week_start,
        "week_end": plan.week_end,
        "status": plan.status,
        "items": [
            {
                "day_of_week": i.day_of_week,
                "start_time": i.start_time,
                "end_time": i.end_time,
                "title": i.title,
                "description": i.description,
                "is_fixed": i.is_fixed
            }
            for i in plan.items
        ]
    }

    student_dict = {
        "id": student.id,
        "name": student.name,
        "grade": student.grade
    }

    if format == "excel":
        output = export_plan_to_excel(plan_dict, student_dict)
        filename = quote(f"{student.name}_学习计划.xlsx", safe='')
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"}
        )
    elif format == "pdf":
        output = export_plan_to_pdf(plan_dict, student_dict)
        filename = quote(f"{student.name}_学习计划.pdf", safe='')
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"}
        )
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use 'excel' or 'pdf'")
