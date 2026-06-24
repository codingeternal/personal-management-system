from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from datetime import datetime
from app.database import Base


class Investment(Base):
    __tablename__ = "investments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # stock, fund, bond, crypto, real_estate, other
    amount = Column(Float, nullable=False)
    cost_basis = Column(Float, nullable=False)
    current_price = Column(Float, default=0)
    total_value = Column(Float, default=0)
    return_rate = Column(Float, default=0)
    purchase_date = Column(Date, nullable=False)
    note = Column(String, nullable=True)
    last_analysis = Column(String, nullable=True)
    analysis_updated_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)