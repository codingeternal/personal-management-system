from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, Any, Dict, List
import base64
import json

from app.database import get_db
from app.services.ai_service import parse_user_input, analyze_investments
from app.models.diet import DietRecord
from app.models.fitness import WorkoutRecord
from app.models.finance import Transaction
from app.models.study import LearningRecord, LearningGoal
from app.models.investment import Investment

router = APIRouter(prefix="/api/ai", tags=["ai"])


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    success: bool
    intent: str
    data: Optional[Any] = None
    summary: str
    analysis: Optional[str] = None
    stored: bool = False


async def process_uploaded_file(file: UploadFile) -> Optional[dict]:
    if not file:
        return None

    try:
        content = await file.read()

        if file.content_type and file.content_type.startswith('image/'):
            base64_data = base64.b64encode(content).decode('utf-8')
            return {
                "type": "image",
                "filename": file.filename,
                "media_type": file.content_type,
                "data": base64_data
            }
        else:
            text_content = content.decode('utf-8', errors='ignore')
            return {
                "type": "document",
                "filename": file.filename,
                "media_type": file.content_type,
                "data": text_content[:5000]
            }
    except Exception as e:
        return None


@router.post("/chat", response_model=ChatResponse)
async def chat(
    message: str = Form(...),
    files: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db)
):
    processed_files = []
    for f in files:
        processed = await process_uploaded_file(f)
        if processed:
            processed_files.append(processed)

    full_message = message
    if processed_files:
        file_descriptions = []
        for pf in processed_files:
            if pf["type"] == "image":
                file_descriptions.append(f"[用户上传了图片: {pf['filename']}]")
            else:
                file_descriptions.append(f"[用户上传了文件: {pf['filename']}]")

        full_message = message + "\n" + "\n".join(file_descriptions)

    result = await parse_user_input(full_message)

    intent = result.get("intent", "unknown")
    summary = result.get("summary", "")
    data = result.get("data", {})
    confidence = result.get("confidence", 0)

    # Direct pattern detection for investment assets (bypasses AI parsing for simple cases)
    # Pattern: "资产名称 数字" or "资产名称 数字 元"
    import re
    try:
        direct_pattern = re.match(r'^([^\d\s]+)\s+([\d.]+)\s*(元)?$', str(message).strip())
        if direct_pattern and intent != "investment":
            name = direct_pattern.group(1)
            amount = float(direct_pattern.group(2))
            # Determine category from name
            if any(k in name for k in ['余额宝', '支付宝']):
                category = 'digital'
            elif any(k in name for k in ['基金', 'ETF']):
                category = 'fund'
            elif any(k in name for k in ['股票']):
                category = 'stock'
            elif any(k in name for k in ['黄金']):
                category = 'gold'
            else:
                category = 'other'

            intent = 'investment'
            data = [{'name': name, 'amount': amount, 'category': category}]
            summary = f"已更新资产记录：{name}({amount}元)"
    except Exception:
        pass

    if intent == "error" or intent == "unknown":
        return ChatResponse(
            success=False,
            intent=intent,
            data=data,
            summary=summary,
            stored=False
        )

    try:
        stored = False
        today = date.today().isoformat()

        if intent == "diet":
            # Handle both single record and multiple records (list)
            records_to_store = data if isinstance(data, list) else [data]
            today_date = date.today()

            for record in records_to_store:
                # Use today if no date provided or if date is not valid/reasonable
                date_str = record.get("date")
                if not date_str or len(date_str) < 10:
                    date_val = today_date
                else:
                    try:
                        parsed_date = date.fromisoformat(date_str) if isinstance(date_str, str) else date_str
                        # Validate date is reasonable (within ±7 days of today)
                        days_diff = abs((parsed_date - today_date).days)
                        if days_diff > 7:
                            date_val = today_date  # Invalid/ unreasonable date, use today
                        else:
                            date_val = parsed_date
                    except:
                        date_val = today_date
                record_data = {
                    "date": date_val,
                    "meal_type": record.get("meal_type", "snack"),
                    "food_name": record.get("food_name", "未知食物"),
                    "calories": float(record.get("calories", 0)) if record.get("calories") else 0,
                    "protein": float(record.get("protein", 0)) if record.get("protein") else 0,
                    "carbs": float(record.get("carbs", 0)) if record.get("carbs") else 0,
                    "fat": float(record.get("fat", 0)) if record.get("fat") else 0,
                }
                db_record = DietRecord(**record_data)
                db.add(db_record)

            db.commit()
            stored = True

        elif intent == "fitness":
            date_str = data.get("date", today)
            date_val = date.fromisoformat(date_str) if isinstance(date_str, str) else date_str
            record_data = {
                "date": date_val,
                "duration": int(data.get("duration", 60)),
                "exercises": [],
                "notes": data.get("notes", ""),
            }
            db_record = WorkoutRecord(**record_data)
            db.add(db_record)
            db.commit()
            stored = True

        elif intent == "finance":
            # Handle both single record and multiple records (list)
            records_to_store = data if isinstance(data, list) else [data]

            for record in records_to_store:
                date_str = record.get("date", today)
                # Support both datetime and date formats
                if isinstance(date_str, str):
                    if " " in date_str or ":" in date_str:
                        # Try datetime format first
                        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
                            try:
                                date_val = datetime.strptime(date_str, fmt)
                                break
                            except ValueError:
                                continue
                        else:
                            date_val = datetime.fromisoformat(date_str)
                    else:
                        date_val = date.fromisoformat(date_str)
                else:
                    date_val = date_str

                category = record.get("category", "其他")
                note = record.get("note", "")
                amount = float(record.get("amount", 0))
                tx_type = record.get("type", "expense")

                # Check for duplicate: same date, amount, category, type
                existing = db.query(Transaction).filter(
                    Transaction.date == date_val,
                    Transaction.amount == amount,
                    Transaction.category == category,
                    Transaction.type == tx_type
                ).first()

                if existing:
                    # Update balance if new one exists
                    if record.get("balance"):
                        existing.balance = float(record.get("balance"))
                        db.commit()
                else:
                    record_data = {
                        "date": date_val,
                        "type": tx_type,
                        "amount": amount,
                        "category": category,
                        "note": note,
                        "balance": float(record.get("balance")) if record.get("balance") else None,
                    }
                    db_record = Transaction(**record_data)
                    db.add(db_record)

                    # Create associated diet record for food expenses (餐饮)
                    if category == "餐饮" and tx_type == "expense" and note:
                        diet_record = DietRecord(
                            date=date_val,
                            meal_type="snack",
                            food_name=note.replace("美团外卖-", "").replace("美团-", ""),
                            calories=0,
                            protein=0, carbs=0, fat=0
                        )
                        db.add(diet_record)

                    # Create associated investment record for investment expenses
                    investment_keywords = ["股票", "基金", "债券", "投资", "买入"]
                    if any(keyword in note for keyword in investment_keywords):
                        investment_name = note.replace("买入", "").replace("股票", "").replace("基金", "").strip()
                        if investment_name:
                            investment_record = Investment(
                                name=investment_name,
                                type="stock" if "股票" in note else "fund",
                                amount=1,
                                cost_basis=amount,
                                current_price=amount,
                                total_value=amount,
                                return_rate=0,
                                purchase_date=date_val if isinstance(date_val, date) else date.today(),
                                note=f"通过银行短信记录"
                            )
                            db.add(investment_record)

            db.commit()
            stored = True

        elif intent == "study":
            # Handle both single record and multiple records (list)
            records_to_store = data if isinstance(data, list) else [data]
            today_date = date.today()

            for record in records_to_store:
                date_str = record.get("date", today)
                date_val = date.fromisoformat(date_str) if isinstance(date_str, str) else date_str
                record_data = {
                    "date": date_val,
                    "goal_id": record.get("goal_id"),
                    "hours": float(record.get("hours", 1)),
                    "content": record.get("content", ""),
                    "analysis": record.get("analysis", ""),
                    "summary": record.get("summary", ""),
                }
                db_record = LearningRecord(**record_data)
                db.add(db_record)

            db.commit()
            stored = True

        elif intent == "investment":
            # Handle investment asset updates (余额宝, 支付宝, funds, gold, etc.)
            records_to_store = data if isinstance(data, list) else [data]
            today_date = date.today()

            for record in records_to_store:
                # Map AI category to Investment type
                category_map = {
                    "digital": "other",
                    "fund": "fund",
                    "stock": "stock",
                    "gold": "other",
                    "bond": "bond",
                    "crypto": "crypto",
                    "real_estate": "real_estate",
                    "other": "other"
                }
                inv_type = category_map.get(record.get("category", "other"), "other")

                record_data = {
                    "name": record.get("name", "未知资产"),
                    "type": inv_type,
                    "amount": 1,  # Number of units
                    "cost_basis": float(record.get("amount", 0)),
                    "current_price": float(record.get("amount", 0)),
                    "total_value": float(record.get("amount", 0)),
                    "return_rate": 0,
                    "purchase_date": today_date,
                    "note": record.get("note", ""),
                }

                # Check if asset with same name exists
                existing = db.query(Investment).filter(Investment.name == record.get("name")).first()
                if existing:
                    # Update existing asset
                    for key, value in record_data.items():
                        setattr(existing, key, value)
                else:
                    db_record = Investment(**record_data)
                    db.add(db_record)

            db.commit()
            stored = True

            # Trigger AI analysis after investment update
            try:
                db_investments = db.query(Investment).all()
                investments_data = [
                    {
                        "name": inv.name,
                        "type": inv.type,
                        "amount": inv.amount,
                        "cost_basis": inv.cost_basis,
                        "current_price": inv.current_price,
                        "total_value": inv.total_value,
                        "return_rate": inv.return_rate,
                        "purchase_date": inv.purchase_date.isoformat() if inv.purchase_date else "",
                        "note": inv.note
                    }
                    for inv in db_investments
                ]
                if investments_data:
                    analysis_result = await analyze_investments(investments_data)
                    analysis_json = json.dumps({
                        "buffet_analysis": analysis_result["buffet_analysis"],
                        "mongol_analysis": analysis_result["mongol_analysis"],
                        "portfolio_summary": analysis_result["portfolio_summary"]
                    }, ensure_ascii=False)
                    for inv in db_investments:
                        inv.last_analysis = analysis_json
                        inv.analysis_updated_at = datetime.utcnow()
                    db.commit()
            except Exception as e:
                import traceback
                traceback.print_exc()

        return ChatResponse(
            success=True,
            intent=intent,
            data=data,
            summary=summary,
            analysis=data.get("analysis", "") if isinstance(data, dict) and intent == "study" else None,
            stored=stored
        )

    except Exception:
        db.rollback()
        return ChatResponse(
            success=False,
            intent=intent,
            data={},
            summary=f"存储数据时出错: {str(e)}",
            stored=False
        )


class InvestmentAnalysisRequest(BaseModel):
    investments: Optional[List[Dict[str, Any]]] = None
    force_refresh: bool = False


class InvestmentAnalysisResponse(BaseModel):
    buffet_analysis: str
    mongol_analysis: str
    portfolio_summary: str
    from_cache: bool = False


@router.post("/analyze-investments", response_model=InvestmentAnalysisResponse)
async def analyze_investments_endpoint(
    request: InvestmentAnalysisRequest,
    db: Session = Depends(get_db)
):
    db_investments = db.query(Investment).all()
    investments = [
        {
            "name": inv.name,
            "type": inv.type,
            "amount": inv.amount,
            "cost_basis": inv.cost_basis,
            "current_price": inv.current_price,
            "total_value": inv.total_value,
            "return_rate": inv.return_rate,
            "purchase_date": inv.purchase_date.isoformat() if inv.purchase_date else "",
            "note": inv.note
        }
        for inv in db_investments
    ]

    if not investments:
        return InvestmentAnalysisResponse(
            buffet_analysis="暂无投资数据",
            mongol_analysis="暂无投资数据",
            portfolio_summary="请先添加投资记录",
            from_cache=False
        )

    # Check if we have cached analysis and not forcing refresh
    latest_analysis = db_investments[0] if db_investments else None
    cached_analysis = latest_analysis.last_analysis if latest_analysis else None

    if cached_analysis and not request.force_refresh:
        # Return cached analysis
        import json
        try:
            cached_data = json.loads(cached_analysis)
            return InvestmentAnalysisResponse(
                buffet_analysis=cached_data.get("buffet_analysis", ""),
                mongol_analysis=cached_data.get("mongol_analysis", ""),
                portfolio_summary=cached_data.get("portfolio_summary", ""),
                from_cache=True
            )
        except:
            pass

    # Perform new analysis
    try:
        result = await analyze_investments(investments)

        # Save analysis to all investment records
        analysis_json = json.dumps({
            "buffet_analysis": result["buffet_analysis"],
            "mongol_analysis": result["mongol_analysis"],
            "portfolio_summary": result["portfolio_summary"]
        }, ensure_ascii=False)

        for inv in db_investments:
            inv.last_analysis = analysis_json
            inv.analysis_updated_at = datetime.utcnow()
        db.commit()

        return InvestmentAnalysisResponse(
            buffet_analysis=result["buffet_analysis"],
            mongol_analysis=result["mongol_analysis"],
            portfolio_summary=result["portfolio_summary"],
            from_cache=False
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return InvestmentAnalysisResponse(
            buffet_analysis=f"分析失败: {str(e)}",
            mongol_analysis="",
            portfolio_summary=""
        )
