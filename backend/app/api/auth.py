from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import Token
from ..core.security import verify_password, get_password_hash
from ..auth import login

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login_endpoint(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    """User login"""
    return login(db, username, password)


@router.post("/register")
def register(username: str, password: str, db: Session = Depends(get_db)):
    """User registration"""
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    user = User(username=username, hashed_password=get_password_hash(password))
    db.add(user)
    db.commit()
    return {"message": "User created successfully"}
