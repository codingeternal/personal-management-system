from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional


class InvestmentBase(BaseModel):
    name: str
    type: str
    amount: float
    cost_basis: float
    current_price: float = 0
    total_value: float = 0
    return_rate: float = 0
    purchase_date: date
    note: Optional[str] = None


class InvestmentCreate(InvestmentBase):
    pass


class InvestmentUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    amount: Optional[float] = None
    cost_basis: Optional[float] = None
    current_price: Optional[float] = None
    total_value: Optional[float] = None
    return_rate: Optional[float] = None
    purchase_date: Optional[date] = None
    note: Optional[str] = None


class InvestmentResponse(InvestmentBase):
    id: int
    last_analysis: Optional[str] = None
    analysis_updated_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True