from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text
from datetime import datetime

from app.database import Base


class TodoItem(Base):
    __tablename__ = "todo_items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    todo_date = Column(Date, nullable=False, index=True)
    priority = Column(String, default="medium", index=True)  # low, medium, high
    status = Column(String, default="pending", index=True)  # pending, completed, cancelled
    remind_at = Column(DateTime, nullable=True, index=True)
    reminder_sent = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
