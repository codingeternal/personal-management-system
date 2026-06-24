import csv
import html
import io
import json
from datetime import date, datetime

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.encoders import jsonable_encoder
from fastapi.responses import Response
from sqlalchemy import Date as SQLDate, DateTime as SQLDateTime
from sqlalchemy.orm import Session

from app.database import Base, get_db
from app.models.diet import DietRecord
from app.models.finance import Transaction
from app.models.fitness import BodyMetric, WorkoutRecord
from app.models.investment import Investment
from app.models.study import LearningGoal, LearningRecord

router = APIRouter(prefix="/api/data", tags=["data"])

EXPORT_MODELS = {
    "diet": DietRecord,
    "fitness": WorkoutRecord,
    "metrics": BodyMetric,
    "finance": Transaction,
    "study": LearningRecord,
    "goals": LearningGoal,
    "investments": Investment,
}
EXCLUDED_BACKUP_TABLES = {"idioms", "schema_migrations"}


def row_dict(row):
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


@router.get("/backup")
def download_backup(db: Session = Depends(get_db)):
    tables = {}
    for table in Base.metadata.sorted_tables:
        if table.name in EXCLUDED_BACKUP_TABLES:
            continue
        result = db.execute(table.select())
        rows = [dict(zip(result.keys(), row)) for row in result.fetchall()]
        tables[table.name] = rows
    payload = {
        "format": "personal-management-backup",
        "version": 1,
        "created_at": datetime.now().isoformat(),
        "tables": tables,
    }
    content = json.dumps(jsonable_encoder(payload), ensure_ascii=False, indent=2)
    filename = f"personal-management-backup-{date.today().isoformat()}.json"
    return Response(
        content=content,
        media_type="application/json; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def convert_value(column, value):
    if value is None or not isinstance(value, str):
        return value
    if isinstance(column.type, SQLDateTime):
        return datetime.fromisoformat(value)
    if isinstance(column.type, SQLDate):
        return date.fromisoformat(value)
    return value


@router.post("/restore")
async def restore_backup(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = await file.read(20 * 1024 * 1024 + 1)
    if len(raw) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="备份文件不能超过 20MB")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise HTTPException(status_code=400, detail="备份文件格式无效")
    if payload.get("format") != "personal-management-backup" or not isinstance(payload.get("tables"), dict):
        raise HTTPException(status_code=400, detail="不是有效的个人管理系统备份")

    allowed = {table.name: table for table in Base.metadata.sorted_tables if table.name not in EXCLUDED_BACKUP_TABLES}
    supplied = payload["tables"]
    unknown = set(supplied) - set(allowed)
    if unknown:
        raise HTTPException(status_code=400, detail=f"包含未知数据表: {', '.join(sorted(unknown))}")

    counts = {}
    try:
        for table in reversed(Base.metadata.sorted_tables):
            if table.name in supplied and table.name in allowed:
                db.execute(table.delete())
        for table in Base.metadata.sorted_tables:
            if table.name not in supplied or table.name not in allowed:
                continue
            rows = supplied[table.name]
            if not isinstance(rows, list):
                raise ValueError(f"{table.name} 不是列表")
            converted = []
            columns = {column.name: column for column in table.columns}
            for row in rows:
                converted.append({key: convert_value(columns[key], value) for key, value in row.items() if key in columns})
            if converted:
                db.execute(table.insert(), converted)
            counts[table.name] = len(converted)
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"恢复失败: {exc}")
    return {"message": "恢复成功", "tables": counts}


@router.get("/export/{dataset}")
def export_dataset(
    dataset: str,
    format: str = Query("csv", pattern="^(csv|xls)$"),
    db: Session = Depends(get_db),
):
    model = EXPORT_MODELS.get(dataset)
    if not model:
        raise HTTPException(status_code=404, detail="未知数据集")
    records = db.query(model).all()
    rows = [jsonable_encoder(row_dict(record)) for record in records]
    columns = [column.name for column in model.__table__.columns]

    if format == "csv":
        stream = io.StringIO(newline="")
        stream.write("\ufeff")
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
        content = stream.getvalue()
        media_type = "text/csv; charset=utf-8"
    else:
        header = "".join(f"<th>{html.escape(column)}</th>" for column in columns)
        body = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(row.get(column, '')))}</td>" for column in columns) + "</tr>"
            for row in rows
        )
        content = f"<html><head><meta charset='utf-8'></head><body><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></body></html>"
        media_type = "application/vnd.ms-excel; charset=utf-8"

    filename = f"{dataset}-{date.today().isoformat()}.{format}"
    return Response(content=content, media_type=media_type, headers={
        "Content-Disposition": f'attachment; filename="{filename}"'
    })
