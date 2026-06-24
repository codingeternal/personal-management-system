from app.models.diet import DietRecord
from app.models.finance import FinanceModuleLink, Transaction
from app.models.investment import Investment


DIET_CATEGORIES = {"餐饮"}
INVESTMENT_CATEGORIES = {"投资", "理财", "基金", "股票", "证券"}


def meal_type_from_hour(hour: int) -> str:
    if 5 <= hour < 10:
        return "breakfast"
    if 10 <= hour < 15:
        return "lunch"
    if 17 <= hour < 22:
        return "dinner"
    return "snack"


def already_linked(db, transaction_id: int, module: str) -> bool:
    return db.query(FinanceModuleLink.id).filter(
        FinanceModuleLink.transaction_id == transaction_id,
        FinanceModuleLink.module == module,
    ).first() is not None


def link_record(db, transaction_id: int, module: str, target_id: int):
    db.add(FinanceModuleLink(transaction_id=transaction_id, module=module, target_id=target_id))


def sync_transaction_to_modules(db, transaction: Transaction) -> dict:
    result = {"diet": 0, "investment": 0}
    if transaction.type != "expense":
        return result

    if transaction.category in DIET_CATEGORIES and not already_linked(db, transaction.id, "diet"):
        record = DietRecord(
            date=transaction.date.date(),
            meal_type=meal_type_from_hour(transaction.date.hour),
            food_name=f"财务同步餐饮支出 #{transaction.id}",
            calories=0,
            protein=0,
            carbs=0,
            fat=0,
        )
        db.add(record)
        db.flush()
        link_record(db, transaction.id, "diet", record.id)
        result["diet"] += 1

    if transaction.category in INVESTMENT_CATEGORIES and not already_linked(db, transaction.id, "investment"):
        investment = Investment(
            name=f"财务同步投资 #{transaction.id}",
            type="other",
            amount=transaction.amount,
            cost_basis=transaction.amount,
            current_price=transaction.amount,
            total_value=transaction.amount,
            return_rate=0,
            purchase_date=transaction.date.date(),
            note=transaction.note or "由财务流水自动同步",
        )
        db.add(investment)
        db.flush()
        link_record(db, transaction.id, "investment", investment.id)
        result["investment"] += 1
    return result


def sync_all_transactions_to_modules(db) -> dict:
    summary = {"checked": 0, "diet": 0, "investment": 0}
    rows = db.query(Transaction).order_by(Transaction.id.asc()).all()
    for transaction in rows:
        summary["checked"] += 1
        created = sync_transaction_to_modules(db, transaction)
        summary["diet"] += created["diet"]
        summary["investment"] += created["investment"]
    db.commit()
    return summary
