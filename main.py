from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models, schemas
import bcrypt

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create user
@app.post("/users/", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    hashed_pw = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    db_user = models.User(username=user.username, password_hash=hashed_pw.decode('utf-8'), role=user.role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Get all users (Admin only)
@app.get("/users/", response_model=list[schemas.UserOut])
def list_users(role: str, db: Session = Depends(get_db)):
    if role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    return db.query(models.User).all()

# Deactivate user (Admin only)
@app.put("/users/{user_id}/deactivate")
def deactivate_user(user_id: int, role: str, db: Session = Depends(get_db)):
    if role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    return {"message": f"User {user.username} deactivated"}

from fastapi import Query
import models, schemas

# Create record
@app.post("/records/", response_model=schemas.RecordOut)
def create_record(record: schemas.RecordCreate, db: Session = Depends(get_db)):
    db_record = models.FinancialRecord(**record.dict())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

# View all records with optional filters
@app.get("/records/", response_model=list[schemas.RecordOut])
def list_records(
    db: Session = Depends(get_db),
    type: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
):
    query = db.query(models.FinancialRecord)
    if type:
        query = query.filter(models.FinancialRecord.type == type)
    if category:
        query = query.filter(models.FinancialRecord.category == category)
    if start_date and end_date:
        query = query.filter(models.FinancialRecord.date.between(start_date, end_date))
    return query.all()

# Update record
@app.put("/records/{record_id}", response_model=schemas.RecordOut)
def update_record(record_id: int, record: schemas.RecordCreate, db: Session = Depends(get_db)):
    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    for key, value in record.dict().items():
        setattr(db_record, key, value)
    db.commit()
    db.refresh(db_record)
    return db_record

# Delete record
@app.delete("/records/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db)):
    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(db_record)
    db.commit()
    return {"message": f"Record {record_id} deleted"}

from sqlalchemy import func
from datetime import date, timedelta

# Dashboard summary: totals
@app.get("/analytics/summary", response_model=schemas.SummaryOut)
def get_summary(db: Session = Depends(get_db)):
    income = db.query(func.sum(models.FinancialRecord.amount)).filter(models.FinancialRecord.type == "income").scalar() or 0
    expenses = db.query(func.sum(models.FinancialRecord.amount)).filter(models.FinancialRecord.type == "expense").scalar() or 0
    return {
        "total_income": income,
        "total_expenses": expenses,
        "net_balance": income - expenses
    }

# Category-wise totals
@app.get("/analytics/category", response_model=schemas.CategorySummaryOut)
def category_summary(db: Session = Depends(get_db)):
    results = db.query(models.FinancialRecord.category, func.sum(models.FinancialRecord.amount)).group_by(models.FinancialRecord.category).all()
    return {"category_totals": {cat: total for cat, total in results}}

# Recent activity (last 5 records)
@app.get("/analytics/recent", response_model=schemas.RecentActivityOut)
def recent_activity(db: Session = Depends(get_db)):
    records = db.query(models.FinancialRecord).order_by(models.FinancialRecord.date.desc()).limit(5).all()
    return {"recent_records": records}

# Monthly trends (group by month)
@app.get("/analytics/trends", response_model=schemas.TrendOut)
def monthly_trends(db: Session = Depends(get_db)):
    results = db.query(
        func.strftime("%Y-%m", models.FinancialRecord.date),
        func.sum(models.FinancialRecord.amount)
    ).group_by(func.strftime("%Y-%m", models.FinancialRecord.date)).all()
    return {"monthly_trends": {month: total for month, total in results}}


def check_role(required_roles: list[str], user_role: str):
    if user_role not in required_roles:
        raise HTTPException(status_code=403, detail="Not authorized")

@app.post("/users/", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)  # Only admin can create users
    hashed_pw = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    db_user = models.User(username=user.username, password_hash=hashed_pw.decode('utf-8'), role=user.role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/", response_model=list[schemas.UserOut])
def list_users(role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)  # Only admin can list all users
    return db.query(models.User).all()

@app.put("/users/{user_id}/deactivate")
def deactivate_user(user_id: int, role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)  # Only admin can deactivate
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    return {"message": f"User {user.username} deactivated"}

@app.post("/records/", response_model=schemas.RecordOut)
def create_record(record: schemas.RecordCreate, role: str, db: Session = Depends(get_db)):
    check_role(["admin", "analyst"], role)  # Admin & Analyst can create
    db_record = models.FinancialRecord(**record.dict())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@app.get("/records/", response_model=list[schemas.RecordOut])
def list_records(role: str, db: Session = Depends(get_db), type: str | None = None, category: str | None = None, start_date: str | None = None, end_date: str | None = None):
    check_role(["admin", "analyst", "viewer"], role)  # Everyone can view
    query = db.query(models.FinancialRecord)
    if type:
        query = query.filter(models.FinancialRecord.type == type)
    if category:
        query = query.filter(models.FinancialRecord.category == category)
    if start_date and end_date:
        query = query.filter(models.FinancialRecord.date.between(start_date, end_date))
    return query.all()

@app.put("/records/{record_id}", response_model=schemas.RecordOut)
def update_record(record_id: int, record: schemas.RecordCreate, role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)  # Only admin can update
    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    for key, value in record.dict().items():
        setattr(db_record, key, value)
    db.commit()
    db.refresh(db_record)
    return db_record

@app.delete("/records/{record_id}")
def delete_record(record_id: int, role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)  # Only admin can delete
    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(db_record)
    db.commit()
    return {"message": f"Record {record_id} deleted"}

@app.get("/analytics/summary", response_model=schemas.SummaryOut)
def get_summary(role: str, db: Session = Depends(get_db)):
    check_role(["admin", "analyst", "viewer"], role)  # Everyone can view summaries
    income = db.query(func.sum(models.FinancialRecord.amount)).filter(models.FinancialRecord.type == "income").scalar() or 0
    expenses = db.query(func.sum(models.FinancialRecord.amount)).filter(models.FinancialRecord.type == "expense").scalar() or 0
    return {"total_income": income, "total_expenses": expenses, "net_balance": income - expenses}


from fastapi import HTTPException

@app.post("/users/", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)
    existing = db.query(models.User).filter(models.User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed_pw = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    db_user = models.User(
        username=user.username,
        password_hash=hashed_pw.decode('utf-8'),
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.put("/records/{record_id}", response_model=schemas.RecordOut)
def update_record(record_id: int, record: schemas.RecordCreate, role: str, db: Session = Depends(get_db)):
    check_role(["admin"], role)
    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    for key, value in record.dict().items():
        setattr(db_record, key, value)
    db.commit()
    db.refresh(db_record)
    return db_record

import models
from database import engine

# Create all tables if they don't exist
models.Base.metadata.create_all(bind=engine)
