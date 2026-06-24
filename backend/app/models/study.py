from sqlalchemy import Column, Integer, String, Float, Date, Text
from app.database import Base


class LearningGoal(Base):
    __tablename__ = "learning_goals"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    target_hours = Column(Float, default=0)
    deadline = Column(Date, nullable=True, index=True)
    status = Column(String, default="in_progress", index=True)  # in_progress, completed, abandoned


class LearningRecord(Base):
    __tablename__ = "learning_records"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    goal_id = Column(Integer, nullable=True)
    hours = Column(Float, default=0)
    content = Column(Text, nullable=True)
    analysis = Column(Text, nullable=True)  # AI 学习分析
    summary = Column(Text, nullable=True)   # AI 学习总结
