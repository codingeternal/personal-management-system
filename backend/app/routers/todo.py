from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.todo import TodoItem
from app.schemas.todo import TodoItemCreate, TodoItemResponse, TodoItemUpdate

router = APIRouter(prefix="/api/todos", tags=["todos"])


@router.get("/", response_model=List[TodoItemResponse])
def list_todos(
    response: Response,
    todo_date: Optional[date] = None,
    status: Optional[str] = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(TodoItem)
    if todo_date:
        query = query.filter(TodoItem.todo_date == todo_date)
    if status and status != "all":
        query = query.filter(TodoItem.status == status)
    total = query.count()
    response.headers["X-Total-Count"] = str(total)
    response.headers["Access-Control-Expose-Headers"] = "X-Total-Count"
    return query.order_by(
        TodoItem.status.asc(),
        TodoItem.priority.desc(),
        TodoItem.remind_at.is_(None),
        TodoItem.remind_at.asc(),
        TodoItem.created_at.desc(),
    ).offset(offset).limit(limit).all()


@router.get("/summary")
def todo_summary(db: Session = Depends(get_db)):
    today = date.today()
    rows = db.query(TodoItem.status, func.count(TodoItem.id)).filter(
        TodoItem.todo_date == today
    ).group_by(TodoItem.status).all()
    data = {status: count for status, count in rows}
    overdue = db.query(TodoItem).filter(
        TodoItem.status == "pending",
        TodoItem.todo_date < today,
    ).count()
    return {
        "today_pending": data.get("pending", 0),
        "today_completed": data.get("completed", 0),
        "today_cancelled": data.get("cancelled", 0),
        "overdue": overdue,
    }


@router.get("/due", response_model=List[TodoItemResponse])
def due_todos(db: Session = Depends(get_db)):
    now = datetime.now()
    return db.query(TodoItem).filter(
        TodoItem.status == "pending",
        TodoItem.remind_at.isnot(None),
        TodoItem.remind_at <= now,
        TodoItem.reminder_sent == False,
    ).order_by(TodoItem.remind_at.asc()).limit(20).all()


@router.post("/", response_model=TodoItemResponse)
def create_todo(item: TodoItemCreate, db: Session = Depends(get_db)):
    todo = TodoItem(**item.model_dump())
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.put("/{todo_id}", response_model=TodoItemResponse)
def update_todo(todo_id: int, item: TodoItemUpdate, db: Session = Depends(get_db)):
    todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    data = item.model_dump(exclude_unset=True)
    if data.get("status") == "completed" and todo.status != "completed":
        data["completed_at"] = datetime.now()
    if "remind_at" in data:
        data["reminder_sent"] = False
    for key, value in data.items():
        setattr(todo, key, value)
    db.commit()
    db.refresh(todo)
    return todo


@router.post("/{todo_id}/complete", response_model=TodoItemResponse)
def complete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.status = "completed"
    todo.completed_at = datetime.now()
    db.commit()
    db.refresh(todo)
    return todo


@router.post("/{todo_id}/reminded", response_model=TodoItemResponse)
def mark_reminded(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.reminder_sent = True
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoItem).filter(TodoItem.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return {"message": "Deleted successfully"}
