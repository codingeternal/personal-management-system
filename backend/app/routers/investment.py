from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.investment import Investment
from app.schemas.investment import InvestmentCreate, InvestmentUpdate, InvestmentResponse

router = APIRouter(prefix="/api/investments", tags=["investments"])


@router.get("", response_model=List[InvestmentResponse])
def get_investments(db: Session = Depends(get_db)):
    return db.query(Investment).order_by(Investment.purchase_date.desc()).all()


@router.post("", response_model=InvestmentResponse)
def create_investment(investment: InvestmentCreate, db: Session = Depends(get_db)):
    # Calculate total_value and return_rate if not provided
    data = investment.model_dump()
    if data.get('current_price') and data.get('amount'):
        data['total_value'] = data['current_price'] * data['amount']
    if data.get('cost_basis') and data.get('current_price') and data.get('cost_basis') > 0:
        data['return_rate'] = round(((data['current_price'] - data['cost_basis']) / data['cost_basis']) * 100, 2)

    db_investment = Investment(**data)
    db.add(db_investment)
    db.commit()
    db.refresh(db_investment)

    # Round return_rate to 2 decimal places
    if db_investment.return_rate:
        db_investment.return_rate = round(db_investment.return_rate, 2)
        db.commit()
        db.refresh(db_investment)

    return db_investment


@router.put("/{investment_id}", response_model=InvestmentResponse)
def update_investment(investment_id: int, investment: InvestmentUpdate, db: Session = Depends(get_db)):
    db_investment = db.query(Investment).filter(Investment.id == investment_id).first()
    if not db_investment:
        raise HTTPException(status_code=404, detail="Investment not found")

    update_data = investment.model_dump(exclude_unset=True)

    # Recalculate if price changed
    if 'current_price' in update_data or 'amount' in update_data:
        current_price = update_data.get('current_price', db_investment.current_price)
        amount = update_data.get('amount', db_investment.amount)
        cost_basis = update_data.get('cost_basis', db_investment.cost_basis)

        update_data['total_value'] = current_price * amount
        if cost_basis > 0:
            update_data['return_rate'] = round(((current_price - cost_basis) / cost_basis) * 100, 2)

    for key, value in update_data.items():
        setattr(db_investment, key, value)

    db.commit()
    db.refresh(db_investment)
    return db_investment


@router.delete("/{investment_id}")
def delete_investment(investment_id: int, db: Session = Depends(get_db)):
    db_investment = db.query(Investment).filter(Investment.id == investment_id).first()
    if not db_investment:
        raise HTTPException(status_code=404, detail="Investment not found")
    db.delete(db_investment)
    db.commit()
    return {"message": "Deleted successfully"}