from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Idiom(Base):
    __tablename__ = "idioms"

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String(20), nullable=False, index=True)
    definition = Column(Text, nullable=False)
    example = Column(Text, default="")
    difficulty = Column(Integer, default=1)  # 1-5
    category = Column(String(50), default="")  # e.g. "为人处世", "治国理政"

    progress = relationship("IdiomProgress", back_populates="idiom", uselist=False)
    favorites = relationship("IdiomFavorite", back_populates="idiom")


class IdiomProgress(Base):
    __tablename__ = "idiom_progress"

    id = Column(Integer, primary_key=True, index=True)
    idiom_id = Column(Integer, ForeignKey("idioms.id"), unique=True)
    learned = Column(Boolean, default=False)
    mastery_level = Column(Integer, default=0)  # 0-5
    practice_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    last_practiced = Column(DateTime, default=datetime.utcnow)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.practice_count is None:
            self.practice_count = 0
        if self.correct_count is None:
            self.correct_count = 0
        if self.mastery_level is None:
            self.mastery_level = 0

    idiom = relationship("Idiom", back_populates="progress")


class IdiomJielong(Base):
    __tablename__ = "idiom_jielong"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    last_idiom = Column(String(20), nullable=False)
    expected_char = Column(String(4), nullable=False)
    round = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class IdiomFavorite(Base):
    __tablename__ = "idiom_favorites"

    id = Column(Integer, primary_key=True, index=True)
    idiom_id = Column(Integer, ForeignKey("idioms.id"), unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    idiom = relationship("Idiom", back_populates="favorites")


class IdiomChatLog(Base):
    __tablename__ = "idiom_chat_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    role = Column(String(10), nullable=False)  # "user" or "assistant"
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)