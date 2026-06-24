from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.diet import DietRecord
from app.models.finance import Transaction
from app.models.fitness import WorkoutRecord
from app.models.study import LearningRecord

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def serialize_activity(kind, record):
    if kind == "diet":
        return {"id": f"diet-{record.id}", "type": kind, "title": record.food_name,
                "date": record.date.isoformat(), "value": f"{record.calories:g}千卡"}
    if kind == "fitness":
        return {"id": f"fitness-{record.id}", "type": kind, "title": record.notes or "运动训练",
                "date": record.date.isoformat(), "value": f"{record.duration}分钟"}
    if kind == "finance":
        return {"id": f"finance-{record.id}", "type": kind,
                "title": f"{'收入' if record.type == 'income' else '支出'} - {record.category}",
                "date": record.date.date().isoformat(), "value": f"{record.amount:g}元"}
    return {"id": f"study-{record.id}", "type": kind, "title": record.content or "学习记录",
            "date": record.date.isoformat(), "hours": record.hours}


@router.get("")
def get_dashboard(db: Session = Depends(get_db)):
    today = date.today()
    week_start = today - timedelta(days=6)
    month_start = today.replace(day=1)
    next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
    month_start_dt = datetime.combine(month_start, time.min)
    next_month_dt = datetime.combine(next_month, time.min)

    today_calories = db.query(func.coalesce(func.sum(DietRecord.calories), 0)).filter(
        DietRecord.date == today
    ).scalar()
    total_workouts = db.query(func.count(WorkoutRecord.id)).scalar()
    total_study_hours = db.query(func.coalesce(func.sum(LearningRecord.hours), 0)).scalar()

    month_transactions = db.query(Transaction).filter(
        Transaction.date >= month_start_dt, Transaction.date < next_month_dt
    ).order_by(Transaction.date.desc()).all()
    income = sum(t.amount for t in month_transactions if t.type == "income")
    expense = sum(t.amount for t in month_transactions if t.type == "expense")
    latest_balance = next((t.balance for t in month_transactions if t.balance is not None), None)

    weekly_rows = db.query(DietRecord.date, func.sum(DietRecord.calories)).filter(
        DietRecord.date >= week_start, DietRecord.date <= today
    ).group_by(DietRecord.date).all()
    weekly_map = {row[0]: float(row[1] or 0) for row in weekly_rows}
    weekly_diet = [
        {"date": (week_start + timedelta(days=i)).isoformat(),
         "calories": weekly_map.get(week_start + timedelta(days=i), 0)}
        for i in range(7)
    ]

    recent_groups = [
        ("diet", db.query(DietRecord).order_by(DietRecord.date.desc(), DietRecord.id.desc()).limit(3).all()),
        ("fitness", db.query(WorkoutRecord).order_by(WorkoutRecord.date.desc(), WorkoutRecord.id.desc()).limit(2).all()),
        ("finance", db.query(Transaction).order_by(Transaction.date.desc(), Transaction.id.desc()).limit(3).all()),
        ("study", db.query(LearningRecord).order_by(LearningRecord.date.desc(), LearningRecord.id.desc()).limit(2).all()),
    ]
    activities = [serialize_activity(kind, record) for kind, rows in recent_groups for record in rows]
    activities.sort(key=lambda item: item["date"], reverse=True)

    return {
        "stats": {
            "today_calories": round(float(today_calories)),
            "total_workouts": total_workouts,
            "month_balance": latest_balance if latest_balance is not None else round(income - expense, 2),
            "total_study_hours": round(float(total_study_hours), 1),
        },
        "weekly_diet": weekly_diet,
        "monthly_finance": {"income": income, "expense": expense},
        "recent_activities": activities[:6],
    }
