from pydantic import BaseModel
from datetime import date
from typing import Optional


class LearningGoalBase(BaseModel):
    title: str
    description: Optional[str] = None
    target_hours: float = 0
    deadline: Optional[date] = None
    status: str = "in_progress"


class LearningGoalCreate(LearningGoalBase):
    pass


class LearningGoalResponse(LearningGoalBase):
    id: int

    class Config:
        from_attributes = True


class LearningRecordBase(BaseModel):
    date: date
    goal_id: Optional[int] = None
    hours: float = 0
    content: Optional[str] = None
    analysis: Optional[str] = None
    summary: Optional[str] = None


class LearningRecordCreate(LearningRecordBase):
    pass


class LearningRecordResponse(LearningRecordBase):
    id: int

    class Config:
        from_attributes = True
