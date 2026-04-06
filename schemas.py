from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    role: str

class UserOut(BaseModel):
    id: int
    username: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


from datetime import date

class RecordCreate(BaseModel):
    amount: float
    type: str
    category: str
    date: date
    notes: str | None = None

class RecordOut(BaseModel):
    id: int
    amount: float
    type: str
    category: str
    date: date
    notes: str | None

    class Config:
        from_attributes = True

from typing import Dict, List

class SummaryOut(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float

class CategorySummaryOut(BaseModel):
    category_totals: Dict[str, float]

class RecentActivityOut(BaseModel):
    recent_records: List[RecordOut]

class TrendOut(BaseModel):
    monthly_trends: Dict[str, float]  # e.g., {"2026-04": 1200.0}


from pydantic import BaseModel, Field, validator
from datetime import date

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    role: str

    @validator("role")
    def validate_role(cls, v):
        if v not in ["admin", "analyst", "viewer"]:
            raise ValueError("Role must be one of: admin, analyst, viewer")
        return v

class RecordCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Amount must be positive")
    type: str
    category: str
    date: date
    notes: str | None = None

    @validator("type")
    def validate_type(cls, v):
        if v not in ["income", "expense"]:
            raise ValueError("Type must be either 'income' or 'expense'")
        return v
