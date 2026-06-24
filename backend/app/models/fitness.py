from sqlalchemy import Column, Integer, String, Float, Date, JSON
from app.database import Base


class WorkoutPlan(Base):
    __tablename__ = "workout_plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    exercises = Column(JSON, default=[])  # [{"name": "卧推", "sets": 3, "reps": 10}]
    frequency = Column(String, nullable=False)  # weekly, daily, custom


class WorkoutRecord(Base):
    __tablename__ = "workout_records"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    plan_id = Column(Integer, nullable=True)
    duration = Column(Integer, default=0)  # minutes
    exercises = Column(JSON, default=[])  # actual performed exercises
    notes = Column(String, nullable=True)


class BodyMetric(Base):
    __tablename__ = "body_metrics"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    weight = Column(Float, nullable=True)  # kg
    body_fat = Column(Float, nullable=True)  # percentage
    chest = Column(Float, nullable=True)
    waist = Column(Float, nullable=True)
    hips = Column(Float, nullable=True)
    arm = Column(Float, nullable=True)
    leg = Column(Float, nullable=True)
