import hashlib
import os
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from app.database import SessionLocal
from app.models.finance import SmsImport, Transaction
from app.services.module_sync import sync_transaction_to_modules

CCB_SENDER = "106980095533"
AMOUNT = r"([0-9][0-9,]*(?:\.\d{1,2})?)"
INCOME_RE = re.compile(rf"(?:收入|转入|存入|入账|退款)(?:人民币)?\s*{AMOUNT}\s*元")
EXPENSE_RE = re.compile(rf"(?:支出|消费|转出|取现|扣款|支付)(?:人民币)?\s*{AMOUNT}\s*元")
BALANCE_RE = re.compile(rf"(?:活期余额|账户余额|余额)(?:人民币)?\s*{AMOUNT}\s*元")


@dataclass
class ParsedSms:
    transaction_type: str
    amount: float
    balance: float | None
    category: str


def normalize_sender(value: str | None) -> str:
    return "".join(char for char in (value or "") if char.isdigit())


def parse_ccb_message(body: str) -> ParsedSms | None:
    income = INCOME_RE.search(body or "")
    expense = EXPENSE_RE.search(body or "")
    if bool(income) == bool(expense):
        return None
    match = income or expense
    amount = float(match.group(1).replace(",", ""))
    if amount <= 0:
        return None
    balance_match = BALANCE_RE.search(body or "")
    balance = float(balance_match.group(1).replace(",", "")) if balance_match else None
    transaction_type = "income" if income else "expense"
    return ParsedSms(transaction_type, amount, balance, categorize(body, transaction_type))


def categorize(body: str, transaction_type: str) -> str:
    if transaction_type == "income":
        if "工资" in body or "薪资" in body:
            return "工资"
        if "退款" in body:
            return "退款"
        return "转账收入"
    rules = (
        ("餐饮", ("餐饮", "饭", "餐厅", "美团", "饿了么", "咖啡", "茶饮")),
        ("交通", ("交通", "地铁", "公交", "铁路", "航空", "打车", "滴滴", "加油")),
        ("购物", ("购物", "超市", "商城", "京东", "淘宝", "拼多多")),
        ("医疗", ("医院", "药房", "医疗")),
        ("教育", ("教育", "课程", "书店")),
        ("居住", ("房租", "物业", "水费", "电费", "燃气")),
        ("投资", ("投资", "理财", "基金", "股票", "证券")),
    )
    for category, keywords in rules:
        if any(keyword in body for keyword in keywords):
            return category
    return "其他"


def phone_link_database() -> Path:
    local_app_data = Path(os.environ.get("LOCALAPPDATA", ""))
    root = local_app_data / "Packages" / "Microsoft.YourPhone_8wekyb3d8bbwe" / "LocalCache" / "Indexed"
    candidates = list(root.glob("*/System/Database/phone.db"))
    if not candidates:
        raise FileNotFoundError("未找到 Phone Link 短信数据库")
    return max(candidates, key=lambda path: path.stat().st_mtime)


def phone_timestamp(value: int) -> datetime:
    if value > 100_000_000_000_000_000:
        seconds = value / 10_000_000 - 11_644_473_600
    elif value > 1_000_000_000_000_000:
        seconds = value / 1_000_000
    elif value > 10_000_000_000:
        seconds = value / 1000
    else:
        seconds = value
    return datetime.fromtimestamp(seconds, timezone.utc).astimezone().replace(tzinfo=None)


def read_ccb_messages():
    path = phone_link_database()
    connection = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True, timeout=5)
    try:
        rows = connection.execute(
            "SELECT message_id, from_address, body, timestamp FROM message ORDER BY timestamp"
        ).fetchall()
    finally:
        connection.close()
    return [row for row in rows if normalize_sender(row[1]).endswith(CCB_SENDER)]


def sync_phone_link_sms() -> dict:
    db = SessionLocal()
    summary = {"found": 0, "imported": 0, "skipped": 0, "duplicates": 0}
    try:
        for message_id, sender, body, timestamp in read_ccb_messages():
            summary["found"] += 1
            source_id = f"phone-link:{message_id}"
            if db.query(SmsImport.id).filter(SmsImport.source_message_id == source_id).first():
                summary["duplicates"] += 1
                continue
            parsed = parse_ccb_message(body or "")
            source_time = phone_timestamp(timestamp)
            body_hash = hashlib.sha256((body or "").encode("utf-8")).hexdigest()
            if not parsed:
                db.add(SmsImport(
                    source_message_id=source_id, sender=CCB_SENDER, body_hash=body_hash,
                    source_timestamp=source_time, status="skipped", reason="无法明确识别交易方向或金额",
                ))
                summary["skipped"] += 1
                continue
            transaction = Transaction(
                date=source_time, type=parsed.transaction_type, amount=parsed.amount,
                category=parsed.category, balance=parsed.balance,
                note=f"建设银行短信自动导入 #{message_id}",
            )
            db.add(transaction)
            db.flush()
            sync_transaction_to_modules(db, transaction)
            db.add(SmsImport(
                source_message_id=source_id, sender=CCB_SENDER, body_hash=body_hash,
                source_timestamp=source_time, transaction_id=transaction.id, status="imported",
            ))
            summary["imported"] += 1
        db.commit()
        return summary
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def sms_sync_status() -> dict:
    db = SessionLocal()
    try:
        imported = db.query(SmsImport).filter(SmsImport.status == "imported").count()
        skipped = db.query(SmsImport).filter(SmsImport.status == "skipped").count()
        latest = db.query(SmsImport).order_by(SmsImport.source_timestamp.desc()).first()
        return {
            "available": phone_link_database().exists(), "sender": "********5533",
            "imported": imported, "skipped": skipped,
            "latest": latest.source_timestamp.isoformat() if latest else None,
        }
    finally:
        db.close()
