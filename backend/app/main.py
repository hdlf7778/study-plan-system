from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .api import auth, students, courses, templates, plans, directions
from .database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="学习计划生成系统 API",
    description="为老师/管理员提供学习计划生成服务的后端 API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(students.router, prefix="/api")
app.include_router(courses.router, prefix="/api")
app.include_router(directions.router, prefix="/api")
app.include_router(templates.router, prefix="/api")
app.include_router(plans.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "学习计划生成系统 API", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Initialize default admin user and directions"""
    from .database import SessionLocal
    from .models import User, Direction
    from .core.security import get_password_hash

    db = SessionLocal()

    # Create default admin user
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin = User(
            username="admin",
            hashed_password=get_password_hash("admin123")
        )
        db.add(admin)
        db.commit()

    # Create default directions
    default_directions = ["公务员", "事业单位", "金融银行", "央国企", "其他"]
    for direction_name in default_directions:
        existing = db.query(Direction).filter(Direction.name == direction_name).first()
        if not existing:
            direction = Direction(name=direction_name)
            db.add(direction)

    db.commit()
    db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
