import json
import unittest
from datetime import date, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.diet import DietRecord
from app.models.finance import FinanceModuleLink, Transaction
from app.models.investment import Investment
from app.services.module_sync import sync_transaction_to_modules
from app.services.phone_link_sms import parse_ccb_message


class ApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        cls.Session = sessionmaker(bind=cls.engine)
        Base.metadata.create_all(cls.engine)

        def override_db():
            db = cls.Session()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_db
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        app.dependency_overrides.clear()
        cls.engine.dispose()

    def setUp(self):
        with self.engine.begin() as connection:
            for table in reversed(Base.metadata.sorted_tables):
                connection.execute(table.delete())
        db = self.Session()
        today = date.today()
        db.add_all([
            DietRecord(
                date=today - timedelta(days=index % 5), meal_type="lunch",
                food_name=f"meal-{index}", calories=100 + index,
            )
            for index in range(25)
        ])
        db.commit()
        db.close()

    def test_diet_pagination_and_total_header(self):
        response = self.client.get("/api/diet/", params={"offset": 0, "limit": 10})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 10)
        self.assertEqual(response.headers["x-total-count"], "25")

    def test_date_filter(self):
        today = date.today().isoformat()
        response = self.client.get("/api/diet/", params={"start_date": today, "end_date": today, "limit": 200})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(all(row["date"] == today for row in response.json()))

    def test_dashboard_and_gzip(self):
        response = self.client.get("/api/dashboard", headers={"Accept-Encoding": "gzip"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("stats", response.json())
        self.assertEqual(response.headers.get("content-encoding"), "gzip")

    def test_csv_export(self):
        response = self.client.get("/api/data/export/diet", params={"format": "csv"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("food_name", response.text)
        self.assertIn("meal-0", response.text)

    def test_backup_restore_roundtrip(self):
        backup = self.client.get("/api/data/backup")
        self.assertEqual(backup.status_code, 200)
        with self.engine.begin() as connection:
            connection.execute(DietRecord.__table__.delete())
        restored = self.client.post(
            "/api/data/restore",
            files={"file": ("backup.json", backup.content, "application/json")},
        )
        self.assertEqual(restored.status_code, 200, restored.text)
        self.assertEqual(self.client.get("/api/diet/", params={"limit": 200}).headers["x-total-count"], "25")

    def test_ccb_parser_accepts_explicit_transactions(self):
        expense = parse_ccb_message("您尾号1234账户消费人民币12.50元，余额人民币100元。[建设银行]")
        income = parse_ccb_message("您尾号1234账户收入人民币88.00元，余额人民币188元。[建设银行]")
        self.assertEqual((expense.transaction_type, expense.amount), ("expense", 12.5))
        self.assertEqual((income.transaction_type, income.amount), ("income", 88.0))

    def test_ccb_parser_rejects_non_transaction_message(self):
        self.assertIsNone(parse_ccb_message("验证码123456，请勿泄露。"))

    def test_finance_expense_syncs_to_diet_once(self):
        db = self.Session()
        transaction = Transaction(date=datetime.now(), type="expense", amount=18.8, category="餐饮", note="test")
        db.add(transaction)
        db.flush()
        first = sync_transaction_to_modules(db, transaction)
        second = sync_transaction_to_modules(db, transaction)
        db.commit()
        self.assertEqual(first["diet"], 1)
        self.assertEqual(second["diet"], 0)
        self.assertEqual(db.query(FinanceModuleLink).filter_by(transaction_id=transaction.id, module="diet").count(), 1)
        db.close()

    def test_finance_investment_sync(self):
        db = self.Session()
        transaction = Transaction(date=datetime.now(), type="expense", amount=1000, category="投资", note="fund")
        db.add(transaction)
        db.flush()
        created = sync_transaction_to_modules(db, transaction)
        db.commit()
        self.assertEqual(created["investment"], 1)
        self.assertEqual(db.query(Investment).count(), 1)
        db.close()

    def test_todo_create_due_remind_and_complete(self):
        remind_at = (datetime.now() - timedelta(minutes=1)).replace(microsecond=0).isoformat()
        created = self.client.post("/api/todos/", json={
            "title": "测试提醒",
            "description": "该做事了",
            "todo_date": date.today().isoformat(),
            "priority": "high",
            "remind_at": remind_at,
        })
        self.assertEqual(created.status_code, 200, created.text)
        todo_id = created.json()["id"]

        due = self.client.get("/api/todos/due")
        self.assertEqual(due.status_code, 200)
        self.assertTrue(any(item["id"] == todo_id for item in due.json()))

        reminded = self.client.post(f"/api/todos/{todo_id}/reminded")
        self.assertEqual(reminded.status_code, 200)
        self.assertTrue(reminded.json()["reminder_sent"])

        completed = self.client.post(f"/api/todos/{todo_id}/complete")
        self.assertEqual(completed.status_code, 200)
        self.assertEqual(completed.json()["status"], "completed")


if __name__ == "__main__":
    unittest.main()
