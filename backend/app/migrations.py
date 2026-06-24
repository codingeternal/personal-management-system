from sqlalchemy import text

from app.database import engine


MIGRATIONS = (
    (1, "performance indexes", (
        "CREATE INDEX IF NOT EXISTS ix_diet_records_date ON diet_records (date)",
        "CREATE INDEX IF NOT EXISTS ix_workout_records_date ON workout_records (date)",
        "CREATE INDEX IF NOT EXISTS ix_body_metrics_date ON body_metrics (date)",
        "CREATE INDEX IF NOT EXISTS ix_transactions_date ON transactions (date)",
        "CREATE INDEX IF NOT EXISTS ix_learning_goals_deadline ON learning_goals (deadline)",
        "CREATE INDEX IF NOT EXISTS ix_learning_goals_status ON learning_goals (status)",
        "CREATE INDEX IF NOT EXISTS ix_learning_records_date ON learning_records (date)",
    )),
    (2, "sms import audit", (
        "CREATE TABLE IF NOT EXISTS sms_imports (id INTEGER PRIMARY KEY, source_message_id TEXT NOT NULL UNIQUE, sender TEXT NOT NULL, body_hash TEXT NOT NULL, source_timestamp DATETIME NOT NULL, transaction_id INTEGER, status TEXT NOT NULL DEFAULT 'imported', reason TEXT, imported_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(transaction_id) REFERENCES transactions(id))",
        "CREATE UNIQUE INDEX IF NOT EXISTS ix_sms_imports_source_message_id ON sms_imports (source_message_id)",
    )),
    (3, "finance module links", (
        "CREATE TABLE IF NOT EXISTS finance_module_links (id INTEGER PRIMARY KEY, transaction_id INTEGER NOT NULL, module TEXT NOT NULL, target_id INTEGER NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(transaction_id) REFERENCES transactions(id), UNIQUE(transaction_id, module))",
        "CREATE INDEX IF NOT EXISTS ix_finance_module_links_transaction_id ON finance_module_links (transaction_id)",
    )),
    (4, "daily todo items", (
        "CREATE TABLE IF NOT EXISTS todo_items (id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT, todo_date DATE NOT NULL, priority TEXT DEFAULT 'medium', status TEXT DEFAULT 'pending', remind_at DATETIME, reminder_sent BOOLEAN NOT NULL DEFAULT 0, completed_at DATETIME, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)",
        "CREATE INDEX IF NOT EXISTS ix_todo_items_todo_date ON todo_items (todo_date)",
        "CREATE INDEX IF NOT EXISTS ix_todo_items_status ON todo_items (status)",
        "CREATE INDEX IF NOT EXISTS ix_todo_items_remind_at ON todo_items (remind_at)",
    )),
)


def run_migrations():
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            "version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
        ))
        applied = {row[0] for row in connection.execute(text("SELECT version FROM schema_migrations"))}
        for version, name, statements in MIGRATIONS:
            if version in applied:
                continue
            for statement in statements:
                connection.execute(text(statement))
            connection.execute(
                text("INSERT INTO schema_migrations (version, name) VALUES (:version, :name)"),
                {"version": version, "name": name},
            )
