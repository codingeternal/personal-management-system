from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, UniqueConstraint
from datetime import datetime
from sqlalchemy.orm import relationship
from app.database import Base


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # cash, bank, digital
    balance = Column(Float, default=0)


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    type = Column(String, nullable=False)  # income, expense
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    note = Column(String, nullable=True)
    balance = Column(Float, nullable=True)  # 可用余额


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, nullable=False)
    month = Column(String, nullable=False)  # YYYY-MM
    limit_amount = Column(Float, nullable=False)


class SmsImport(Base):
    __tablename__ = "sms_imports"

    id = Column(Integer, primary_key=True, index=True)
    source_message_id = Column(String, nullable=False, unique=True, index=True)
    sender = Column(String, nullable=False)
    body_hash = Column(String, nullable=False)
    source_timestamp = Column(DateTime, nullable=False)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    status = Column(String, nullable=False, default="imported")
    reason = Column(String, nullable=True)
    imported_at = Column(DateTime, default=datetime.now, nullable=False)


class FinanceModuleLink(Base):
    __tablename__ = "finance_module_links"
    __table_args__ = (UniqueConstraint("transaction_id", "module", name="uq_finance_module_link"),)

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False, index=True)
    module = Column(String, nullable=False)
    target_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
