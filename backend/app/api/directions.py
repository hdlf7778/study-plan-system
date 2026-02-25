from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Direction as DirectionModel
from ..schemas import Direction, DirectionCreate, DirectionUpdate
from ..auth import get_current_user

router = APIRouter(prefix="/directions", tags=["directions"])


@router.get("", response_model=List[Direction])
def get_directions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get all directions"""
    directions = db.query(DirectionModel).offset(skip).limit(limit).all()
    return directions


@router.post("", response_model=Direction)
def create_direction(
    direction: DirectionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create direction"""
    db_direction = DirectionModel(**direction.model_dump())
    db.add(db_direction)
    db.commit()
    db.refresh(db_direction)
    return db_direction


@router.put("/{direction_id}", response_model=Direction)
def update_direction(
    direction_id: int,
    direction: DirectionUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update direction"""
    db_direction = db.query(DirectionModel).filter(DirectionModel.id == direction_id).first()
    if not db_direction:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=404, detail="Direction not found")

    update_data = direction.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_direction, key, value)

    db.commit()
    db.refresh(db_direction)
    return db_direction


@router.delete("/{direction_id}")
def delete_direction(
    direction_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete direction"""
    db_direction = db.query(DirectionModel).filter(DirectionModel.id == direction_id).first()
    if not db_direction:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=404, detail="Direction not found")

    db.delete(db_direction)
    db.commit()
    return {"message": "Direction deleted"}
