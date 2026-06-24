from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.study import LearningGoal, LearningRecord
from app.schemas.study import (
    LearningGoalCreate, LearningGoalResponse,
    LearningRecordCreate, LearningRecordResponse
)
from app.services.pagination import paginate_by_date

router = APIRouter(prefix="/api/study", tags=["study"])


@router.get("/goals", response_model=List[LearningGoalResponse])
def get_learning_goals(db: Session = Depends(get_db)):
    return db.query(LearningGoal).order_by(LearningGoal.deadline.desc()).all()


@router.post("/goals", response_model=LearningGoalResponse)
def create_learning_goal(goal: LearningGoalCreate, db: Session = Depends(get_db)):
    db_goal = LearningGoal(**goal.model_dump())
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal


@router.put("/goals/{goal_id}", response_model=LearningGoalResponse)
def update_learning_goal(goal_id: int, goal: LearningGoalCreate, db: Session = Depends(get_db)):
    db_goal = db.query(LearningGoal).filter(LearningGoal.id == goal_id).first()
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    for key, value in goal.model_dump().items():
        setattr(db_goal, key, value)
    db.commit()
    db.refresh(db_goal)
    return db_goal


@router.delete("/goals/{goal_id}")
def delete_learning_goal(goal_id: int, db: Session = Depends(get_db)):
    db_goal = db.query(LearningGoal).filter(LearningGoal.id == goal_id).first()
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(db_goal)
    db.commit()
    return {"message": "Deleted successfully"}


@router.get("/records", response_model=List[LearningRecordResponse])
def get_learning_records(
    response: Response,
    offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=200),
    start_date: date | None = None, end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(LearningRecord).order_by(LearningRecord.date.desc(), LearningRecord.id.desc())
    return paginate_by_date(query, LearningRecord.date, response, offset, limit, start_date, end_date)


@router.post("/records", response_model=LearningRecordResponse)
def create_learning_record(record: LearningRecordCreate, db: Session = Depends(get_db)):
    db_record = LearningRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.delete("/records/{record_id}")
def delete_learning_record(record_id: int, db: Session = Depends(get_db)):
    db_record = db.query(LearningRecord).filter(LearningRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(db_record)
    db.commit()
    return {"message": "Deleted successfully"}
