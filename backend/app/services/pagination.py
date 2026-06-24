from datetime import date

from fastapi import Response
from sqlalchemy.orm import Query


def paginate_by_date(
    query: Query,
    date_column,
    response: Response,
    offset: int,
    limit: int,
    start_date: date | None,
    end_date: date | None,
):
    if start_date:
        query = query.filter(date_column >= start_date)
    if end_date:
        query = query.filter(date_column <= end_date)
    total = query.order_by(None).count()
    response.headers["X-Total-Count"] = str(total)
    response.headers["Access-Control-Expose-Headers"] = "X-Total-Count"
    return query.offset(offset).limit(limit).all()
