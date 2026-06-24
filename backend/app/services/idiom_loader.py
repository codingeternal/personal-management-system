"""一次性迁移脚本：从 idioms_data.py 导入 974 条成语到 SQLite 数据库"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models.idiom import Idiom

# 导入成语数据
import sys
idiom_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "..", "..", "idiom_system", "idioms_data.py"
)
with open(idiom_path, "r", encoding="utf-8") as f:
    code = f.read()

local_ns = {}
exec(compile(code, idiom_path, "exec"), local_ns)
IDIOMS = local_ns["IDIOMS"]


def load_idioms():
    """导入所有成语到数据库"""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(Idiom).count()
        if existing > 0:
            print(f"数据库已有 {existing} 条成语，跳过导入")
            return existing

        for item in IDIOMS:
            idiom = Idiom(
                id=item["id"],
                word=item["word"],
                definition=item["definition"],
                example=item.get("example", ""),
            )
            db.add(idiom)

        db.commit()
        count = db.query(Idiom).count()
        print(f"成功导入 {count} 条成语")
        return count
    finally:
        db.close()


if __name__ == "__main__":
    load_idioms()