from pydantic import BaseModel
from datetime import date
from typing import Optional, List, Any


class WorkoutPlanBase(BaseModel):
    name: str
    exercises: List[Any] = []
    frequency: str = "weekly"


class WorkoutPlanCreate(WorkoutPlanBase):
    pass


class WorkoutPlanResponse(WorkoutPlanBase):
    id: int

    class Config:
        from_attributes = True


class WorkoutRecordBase(BaseModel):
    date: date
    plan_id: Optional[int] = None
    duration: int = 0
    exercises: List[Any] = []
    notes: Optional[str] = None


class WorkoutRecordCreate(WorkoutRecordBase):
    pass


class WorkoutRecordResponse(WorkoutRecordBase):
    id: int

    class Config:
        from_attributes = True


class BodyMetricBase(BaseModel):
    date: date
    weight: Optional[float] = None
    body_fat: Optional[float] = None
    chest: Optional[float] = None
    waist: Optional[float] = None
    hips: Optional[float] = None
    arm: Optional[float] = None
    leg: Optional[float] = None


class BodyMetricCreate(BodyMetricBase):
    pass


class BodyMetricResponse(BodyMetricBase):
    id: int

    class Config:
        from_attributes = True
