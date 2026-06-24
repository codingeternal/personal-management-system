from pydantic import BaseModel
from datetime import date
from typing import Optional


class DietRecordBase(BaseModel):
    date: date
    meal_type: str
    food_name: str
    calories: float = 0
    protein: float = 0
    carbs: float = 0
    fat: float = 0


class DietRecordCreate(DietRecordBase):
    pass


class DietRecordUpdate(DietRecordBase):
    pass


class DietRecordResponse(DietRecordBase):
    id: int

    class Config:
        from_attributes = True
