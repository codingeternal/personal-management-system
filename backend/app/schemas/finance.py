from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional


class AccountBase(BaseModel):
    name: str
    type: str
    balance: float = 0


class AccountCreate(AccountBase):
    pass


class AccountResponse(AccountBase):
    id: int

    class Config:
        from_attributes = True


class TransactionBase(BaseModel):
    date: datetime
    type: str
    amount: float
    category: str
    account_id: Optional[int] = None
    note: Optional[str] = None
    balance: Optional[float] = None


class TransactionCreate(TransactionBase):
    pass


class TransactionResponse(TransactionBase):
    id: int

    class Config:
        from_attributes = True


class BudgetBase(BaseModel):
    category: str
    month: str
    limit_amount: float


class BudgetCreate(BudgetBase):
    pass


class BudgetResponse(BudgetBase):
    id: int

    class Config:
        from_attributes = True
