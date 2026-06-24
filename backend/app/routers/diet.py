from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.diet import DietRecord
from app.schemas.diet import DietRecordCreate, DietRecordUpdate, DietRecordResponse
from app.services.pagination import paginate_by_date

router = APIRouter(prefix="/api/diet", tags=["diet"])


@router.get("/", response_model=List[DietRecordResponse])
def get_diet_records(
    response: Response,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(DietRecord).order_by(DietRecord.date.desc(), DietRecord.id.desc())
    return paginate_by_date(query, DietRecord.date, response, offset, limit, start_date, end_date)


@router.get("/{record_id}", response_model=DietRecordResponse)
def get_diet_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(DietRecord).filter(DietRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


@router.post("/", response_model=DietRecordResponse)
def create_diet_record(record: DietRecordCreate, db: Session = Depends(get_db)):
    db_record = DietRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.put("/{record_id}", response_model=DietRecordResponse)
def update_diet_record(record_id: int, record: DietRecordUpdate, db: Session = Depends(get_db)):
    db_record = db.query(DietRecord).filter(DietRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    for key, value in record.model_dump().items():
        setattr(db_record, key, value)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.delete("/{record_id}")
def delete_diet_record(record_id: int, db: Session = Depends(get_db)):
    db_record = db.query(DietRecord).filter(DietRecord.id == record_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(db_record)
    db.commit()
    return {"message": "Deleted successfully"}
