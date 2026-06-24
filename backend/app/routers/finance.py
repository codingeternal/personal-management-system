from datetime import date, datetime, time, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.finance import Account, Transaction, Budget
from app.services.module_sync import sync_all_transactions_to_modules, sync_transaction_to_modules
from app.schemas.finance import (
    AccountCreate, AccountResponse,
    TransactionCreate, TransactionResponse,
    BudgetCreate, BudgetResponse
)

router = APIRouter(prefix="/api/finance", tags=["finance"])


@router.get("/summary")
def get_finance_summary(db: Session = Depends(get_db)):
    today = date.today()
    month_start = datetime.combine(today.replace(day=1), time.min)
    next_month_date = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
    next_month = datetime.combine(next_month_date, time.min)
    rows = db.query(
        Transaction.type, func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.date >= month_start, Transaction.date < next_month
    ).group_by(Transaction.type).all()
    totals = {kind: float(amount) for kind, amount in rows}
    latest = db.query(Transaction).filter(
        Transaction.balance.isnot(None)
    ).order_by(Transaction.date.desc(), Transaction.id.desc()).first()
    return {
        "month_income": round(totals.get("income", 0), 2),
        "month_expense": round(totals.get("expense", 0), 2),
        "month_balance": round(totals.get("income", 0) - totals.get("expense", 0), 2),
        "account_balance": latest.balance if latest else None,
    }


@router.get("/accounts", response_model=List[AccountResponse])
def get_accounts(db: Session = Depends(get_db)):
    return db.query(Account).all()


@router.post("/accounts", response_model=AccountResponse)
def create_account(account: AccountCreate, db: Session = Depends(get_db)):
    db_account = Account(**account.model_dump())
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


@router.delete("/accounts/{account_id}")
def delete_account(account_id: int, db: Session = Depends(get_db)):
    db_account = db.query(Account).filter(Account.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    db.delete(db_account)
    db.commit()
    return {"message": "Deleted successfully"}


@router.get("/transactions", response_model=List[TransactionResponse])
def get_transactions(
    response: Response,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Transaction)
    if start_date:
        query = query.filter(Transaction.date >= datetime.combine(start_date, time.min))
    if end_date:
        query = query.filter(Transaction.date < datetime.combine(end_date + timedelta(days=1), time.min))
    total = query.count()
    response.headers["X-Total-Count"] = str(total)
    response.headers["Access-Control-Expose-Headers"] = "X-Total-Count"
    return query.order_by(Transaction.date.desc(), Transaction.id.desc()).offset(offset).limit(limit).all()


@router.post("/transactions", response_model=TransactionResponse)
def create_transaction(transaction: TransactionCreate, db: Session = Depends(get_db)):
    db_transaction = Transaction(**transaction.model_dump())
    db.add(db_transaction)
    db.flush()
    sync_transaction_to_modules(db, db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


@router.post("/sync-modules")
def sync_modules(db: Session = Depends(get_db)):
    return sync_all_transactions_to_modules(db)


@router.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(db_transaction)
    db.commit()
    return {"message": "Deleted successfully"}


@router.get("/budgets", response_model=List[BudgetResponse])
def get_budgets(db: Session = Depends(get_db)):
    return db.query(Budget).all()


@router.post("/budgets", response_model=BudgetResponse)
def create_budget(budget: BudgetCreate, db: Session = Depends(get_db)):
    db_budget = Budget(**budget.model_dump())
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget


@router.delete("/budgets/{budget_id}")
def delete_budget(budget_id: int, db: Session = Depends(get_db)):
    db_budget = db.query(Budget).filter(Budget.id == budget_id).first()
    if not db_budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    db.delete(db_budget)
    db.commit()
    return {"message": "Deleted successfully"}
