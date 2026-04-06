from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "admin", "analyst", "viewer"
    is_active = Column(Boolean, default=True)

from sqlalchemy import Column, Integer, String, Float, Date, Text, ForeignKey
from database import Base

class FinancialRecord(Base):
    __tablename__ = "financial_records"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    type = Column(String, nullable=False)  # "income" or "expense"
    category = Column(String, nullable=False)
    date = Column(Date, nullable=False)
    notes = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"))

