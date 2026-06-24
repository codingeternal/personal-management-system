from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.fitness import WorkoutPlan, WorkoutRecord, BodyMetric
from app.schemas.fitness import (
    WorkoutPlanCreate, WorkoutPlanResponse,
    WorkoutRecordCreate, WorkoutRecordResponse,
    BodyMetricCreate, BodyMetricResponse
)
from app.services.pagination import paginate_by_date

router = APIRouter(prefix="/api/fitness", tags=["fitness"])


@router.get("/plans", response_model=List[WorkoutPlanResponse])
def get_workout_plans(db: Session = Depends(get_db)):
    return db.query(WorkoutPlan).all()


@router.post("/plans", response_model=WorkoutPlanResponse)
def create_workout_plan(plan: WorkoutPlanCreate, db: Session = Depends(get_db)):
    db_plan = WorkoutPlan(**plan.model_dump())
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)
    return db_plan


@router.delete("/plans/{plan_id}")
def delete_workout_plan(plan_id: int, db: Session = Depends(get_db)):
    db_plan = db.query(WorkoutPlan).filter(WorkoutPlan.id == plan_id).first()
    if not db_plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    db.delete(db_plan)
    db.commit()
    return {"message": "Deleted successfully"}


@router.get("/records", response_model=List[WorkoutRecordResponse])
def get_workout_records(
    response: Response,
    offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=200),
    start_date: date | None = None, end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(WorkoutRecord).order_by(WorkoutRecord.date.desc(), WorkoutRecord.id.desc())
    return paginate_by_date(query, WorkoutRecord.date, response, offset, limit, start_date, end_date)


@router.post("/records", response_model=WorkoutRecordResponse)
def create_workout_record(record: WorkoutRecordCreate, db: Session = Depends(get_db)):
    db_record = WorkoutRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.delete("/records/{record_id}")
def delete_workout_record(record_id: int, db: Session = Depends(get_db)):
    db_record = db.query(WorkoutRecord).filter(WorkoutRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(db_record)
    db.commit()
    return {"message": "Deleted successfully"}


@router.get("/metrics", response_model=List[BodyMetricResponse])
def get_body_metrics(
    response: Response,
    offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=200),
    start_date: date | None = None, end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(BodyMetric).order_by(BodyMetric.date.desc(), BodyMetric.id.desc())
    return paginate_by_date(query, BodyMetric.date, response, offset, limit, start_date, end_date)


@router.post("/metrics", response_model=BodyMetricResponse)
def create_body_metric(metric: BodyMetricCreate, db: Session = Depends(get_db)):
    db_metric = BodyMetric(**metric.model_dump())
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return db_metric


@router.delete("/metrics/{metric_id}")
def delete_body_metric(metric_id: int, db: Session = Depends(get_db)):
    db_metric = db.query(BodyMetric).filter(BodyMetric.id == metric_id).first()
    if not db_metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    db.delete(db_metric)
    db.commit()
    return {"message": "Deleted successfully"}
