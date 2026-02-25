from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from openpyxl import load_workbook
from io import BytesIO
from ..database import get_db
from ..models import Course, Direction, CourseType
from ..schemas import CourseCreate, CourseUpdate, CourseImportItem
from ..schemas.course import Course as CourseSchema
from ..auth import get_current_user

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=List[CourseSchema])
def get_courses(
    skip: int = 0,
    limit: int = 100,
    direction_id: Optional[int] = None,
    course_type: Optional[CourseType] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get course list"""
    query = db.query(Course)
    if direction_id:
        query = query.filter(Course.direction_id == direction_id)
    if course_type:
        query = query.filter(Course.type == course_type)
    courses = query.offset(skip).limit(limit).all()
    return courses


@router.post("", response_model=CourseSchema)
def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create course"""
    db_course = Course(**course.model_dump())
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course


@router.get("/{course_id}", response_model=CourseSchema)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get course detail"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.put("/{course_id}", response_model=CourseSchema)
def update_course(
    course_id: int,
    course: CourseUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update course"""
    db_course = db.query(Course).filter(Course.id == course_id).first()
    if not db_course:
        raise HTTPException(status_code=404, detail="Course not found")

    update_data = course.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_course, key, value)

    db.commit()
    db.refresh(db_course)
    return db_course


@router.delete("/{course_id}")
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete course"""
    db_course = db.query(Course).filter(Course.id == course_id).first()
    if not db_course:
        raise HTTPException(status_code=404, detail="Course not found")

    db.delete(db_course)
    db.commit()
    return {"message": "Course deleted"}


@router.post("/import")
async def import_courses_from_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Import courses from Excel file"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only Excel files are supported")

    content = await file.read()
    workbook = load_workbook(filename=BytesIO(content))
    sheet = workbook.active

    courses_created = 0
    errors = []

    # Skip header row, start from row 2
    for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        try:
            if len(row) < 4:
                continue

            title = str(row[0]).strip()
            course_type_str = str(row[1]).strip().lower()
            direction_name = str(row[2]).strip()
            duration = int(row[3]) if row[3] else 60
            live_time_str = str(row[4]).strip() if len(row) > 4 and row[4] else None
            description = str(row[5]).strip() if len(row) > 5 and row[5] else None

            if not title:
                continue

            # Map type string to enum
            type_mapping = {
                "live": CourseType.LIVE,
                "直播": CourseType.LIVE,
                "video": CourseType.VIDEO,
                "录播": CourseType.VIDEO,
                "homework": CourseType.HOMEWORK,
                "作业": CourseType.HOMEWORK,
                "other": CourseType.OTHER,
                "其他": CourseType.OTHER,
            }
            course_type = type_mapping.get(course_type_str, CourseType.OTHER)

            # Find direction by name
            direction = db.query(Direction).filter(Direction.name == direction_name).first()
            direction_id = direction.id if direction else None

            # Parse live_time
            live_time = None
            if live_time_str and live_time_str and live_time_str != "None":
                try:
                    live_time = datetime.strptime(live_time_str, "%Y-%m-%d %H:%M")
                except:
                    pass

            # Check if course already exists
            existing = db.query(Course).filter(Course.title == title).first()
            if existing:
                continue

            # Create course
            db_course = Course(
                title=title,
                type=course_type,
                direction_id=direction_id,
                duration=duration,
                live_time=live_time,
                description=description
            )
            db.add(db_course)
            courses_created += 1

        except Exception as e:
            errors.append(f"Row {row_idx}: {str(e)}")

    db.commit()

    return {
        "message": f"Imported {courses_created} courses",
        "errors": errors[:10]  # Return first 10 errors
    }


@router.get("/template/download")
def download_course_template():
    """Generate and download Excel template for course import"""
    from fastapi.responses import StreamingResponse
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "课程导入模板"

    # Headers
    headers = ["课程标题", "类型", "学科方向", "时长(分钟)", "直播时间", "内容描述"]
    for col, header in enumerate(headers, start=1):
        ws.cell(row=1, column=col, value=header)

    # Example data
    example_data = [
        ["数学直播课", "live", "数学", "90", "2026-02-25 19:00", "二次函数"],
        ["英语录播课", "video", "英语", "60", "", "语法专项"],
        ["编程作业", "homework", "编程", "120", "", "练习题"],
    ]
    for row_idx, row_data in enumerate(example_data, start=2):
        for col_idx, value in enumerate(row_data, start=1):
            ws.cell(row=row_idx, column=col_idx, value=value)

    # Set column widths
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 10
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 20
    ws.column_dimensions["F"].width = 30

    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=course_template.xlsx"}
    )
