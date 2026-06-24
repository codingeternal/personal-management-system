from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class TodoItemBase(BaseModel):
    title: str
    description: Optional[str] = None
    todo_date: date
    priority: str = "medium"
    remind_at: Optional[datetime] = None


class TodoItemCreate(TodoItemBase):
    pass


class TodoItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    todo_date: Optional[date] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    remind_at: Optional[datetime] = None
    reminder_sent: Optional[bool] = None


class TodoItemResponse(TodoItemBase):
    id: int
    status: str
    reminder_sent: bool
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
