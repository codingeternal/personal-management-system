"""成语聊天 API 路由"""
import uuid
import random
import json
from datetime import datetime, date, timedelta
from typing import Optional, Dict, List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from pathlib import Path

from app.database import get_db
from app.models.idiom import Idiom, IdiomProgress, IdiomJielong, IdiomFavorite, IdiomChatLog
from app.services.idiom_service import (
    chat_idiom, explain_idiom, generate_sentence,
    jielong_next, generate_quiz_idioms
)

router = APIRouter(prefix="/api/idiom", tags=["idiom"])

# 进程内 session 存储（用于多轮对话）
idiom_sessions: Dict[str, dict] = {}

# 每日练习题缓存（key: date string, value: questions with answers）
_quiz_cache: Dict[str, List[dict]] = {}

# 成语学习签到记录（进程内，key: date string）
_learning_checkins: Dict[str, bool] = {}


# ==================== 请求/响应模型 ====================
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    mode: str


class JielongStartResponse(BaseModel):
    session_id: str
    first_idiom: str


class JielongContinueRequest(BaseModel):
    session_id: str
    answer: str


class QuizSubmitRequest(BaseModel):
    answers: Dict[str, str]  # {question_index: "A/B/C/D"}


class QuizSubmitResponse(BaseModel):
    score: int  # 0-100
    total: int  # 100
    results: List[dict]


# ==================== 辅助函数 ====================
def get_or_create_session(session_id: Optional[str] = None) -> tuple[str, dict]:
    if not session_id or session_id not in idiom_sessions:
        sid = session_id or str(uuid.uuid4())
        idiom_sessions[sid] = {"mode": "free", "context": []}
        session_id = sid
    return session_id, idiom_sessions[session_id]


def save_chat_log(session_id: str, role: str, message: str, db: Session):
    log = IdiomChatLog(session_id=session_id, role=role, message=message)
    db.add(log)
    db.commit()


# ==================== 核心端点 ====================
@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    """单轮/多轮成语对话"""
    sid, session = get_or_create_session(req.session_id)

    # 检测意图
    msg = req.message.strip()
    mode = session["mode"]

    # 保存用户消息
    save_chat_log(sid, "user", msg, db)

    reply = ""
    if mode == "jielong":
        # 接龙模式：由AI判断用户回答是否正确
        ai_reply = await chat_idiom(msg, session.get("context", []))
        reply = ai_reply
    elif mode == "quiz":
        reply = "请使用 /quiz/daily 获取今日练习题"
    else:
        # 自由问答模式
        reply = await chat_idiom(msg, session.get("context", []))

    # 更新 context（限制最近10条）
    context = session.get("context", [])
    context.append({"role": "user", "content": msg})
    context.append({"role": "assistant", "content": reply})
    if len(context) > 20:
        context[:] = context[-20:]
    session["context"] = context

    # 保存AI回复
    save_chat_log(sid, "assistant", reply, db)

    return ChatResponse(reply=reply, session_id=sid, mode=mode)


@router.get("/explain/{word}")
async def explain(word: str):
    """查询成语解释"""
    reply = await explain_idiom(word)
    return {"word": word, "explanation": reply}


@router.post("/sentence", response_model=dict)
async def sentence(word: str):
    """生成例句"""
    reply = await generate_sentence(word)
    return {"word": word, "sentence": reply}


@router.get("/search/{word}")
async def search_idiom(word: str, db: Session = Depends(get_db)):
    """搜索成语（模糊匹配）"""
    idioms = db.query(Idiom).filter(Idiom.word.like(f"%{word}%")).limit(10).all()
    return {"word": word, "results": [{"id": i.id, "word": i.word, "definition": i.definition} for i in idioms]}


# ==================== 接龙游戏 ====================
@router.post("/jielong/start", response_model=JielongStartResponse)
async def jielong_start(db: Session = Depends(get_db)):
    """开始新的成语接龙"""
    # 随机选一个成语开头
    count = db.query(Idiom).count()
    if count == 0:
        return {"session_id": "", "first_idiom": "暂无成语数据，请先导入"}
    random.seed()
    idiom_obj = db.query(Idiom).offset(random.randint(0, count - 1)).first()
    random.seed()

    first_idiom = idiom_obj.word
    last_char = first_idiom[-1]

    sid = str(uuid.uuid4())
    idiom_sessions[sid] = {"mode": "jielong", "context": [{"role": "assistant", "content": f"游戏开始！第一个成语是「{first_idiom}」，请提供一个以「{last_char}」开头的成语"}]}

    # 记录到DB
    jielong_record = IdiomJielong(session_id=sid, last_idiom=first_idiom, expected_char=last_char, round=1)
    db.add(jielong_record)
    db.commit()

    return JielongStartResponse(session_id=sid, first_idiom=first_idiom)


@router.post("/jielong/continue", response_model=ChatResponse)
async def jielong_continue(req: JielongContinueRequest, db: Session = Depends(get_db)):
    """继续接龙"""
    sid = req.session_id
    if sid not in idiom_sessions:
        return ChatResponse(reply="无有效的接龙session，请重新开始", session_id=sid, mode="jielong")

    session = idiom_sessions[sid]
    session["mode"] = "jielong"

    reply = await chat_idiom(req.answer, session.get("context", []))
    session["context"].append({"role": "user", "content": req.answer})
    session["context"].append({"role": "assistant", "content": reply})

    # 更新DB记录
    record = db.query(IdiomJielong).filter(IdiomJielong.session_id == sid).order_by(IdiomJielong.id.desc()).first()
    if record:
        record.last_idiom = req.answer
        record.expected_char = req.answer[-1]
        record.round += 1
        db.commit()

    return ChatResponse(reply=reply, session_id=sid, mode="jielong")


@router.get("/jielong/status/{session_id}")
async def jielong_status(session_id: str, db: Session = Depends(get_db)):
    """查询接龙状态"""
    if session_id not in idiom_sessions:
        return {"status": "not_found"}
    record = db.query(IdiomJielong).filter(IdiomJielong.session_id == session_id).order_by(IdiomJielong.id.desc()).first()
    if not record:
        return {"status": "not_found"}
    return {
        "session_id": session_id,
        "last_idiom": record.last_idiom,
        "expected_char": record.expected_char,
        "round": record.round
    }


# ==================== 每日练习 ====================
@router.get("/quiz/daily")
async def daily_quiz(db: Session = Depends(get_db)):
    """获取每日练习题（从数据库随机抽取，用作选择题选项）"""
    today = datetime.now().strftime("%Y-%m-%d")

    # 复用今日缓存
    if today in _quiz_cache:
        cached = _quiz_cache[today]
        # 返回不含答案的版本
        questions_for_user = []
        for q in cached:
            questions_for_user.append({
                "num": q["num"],
                "definition": q["definition"],
                "options": q["options"],
                "correct": ""  # 隐藏答案
            })
        return {"questions": questions_for_user, "date": today}

    # 生成本日新题目：随机选10个成语作为题目
    all_idioms = db.query(Idiom).all()
    if len(all_idioms) < 40:
        return {"questions": [], "date": today, "error": "成语数量不足"}

    random.seed(int(today.replace("-", "")))
    question_idioms = random.sample(all_idioms, 10)

    questions = []
    for idx, target in enumerate(question_idioms, 1):
        # 生成选项：1个正确 + 3个随机干扰项成语
        wrong_options = random.sample([i for i in all_idioms if i.id != target.id], 3)
        options = [target.word] + [o.word for o in wrong_options]
        random.shuffle(options)
        correct_letter = ["A", "B", "C", "D"][options.index(target.word)]

        questions.append({
            "num": idx,
            "definition": target.definition,  # 用释义出题
            "options": options,                # 选项是成语
            "correct": correct_letter,
            "correct_idiom": target.word
        })
    # 不要调用 random.seed() 再次播种！只用今日日期做一次播种

    # 缓存（含答案）
    _quiz_cache[today] = questions

    # 返回不含答案的版本
    questions_for_user = []
    for q in questions:
        questions_for_user.append({
            "num": q["num"],
            "definition": q["definition"],  # 显示释义作为题目
            "options": q["options"],
            "correct": ""
        })
    return {"questions": questions_for_user, "date": today}


@router.post("/quiz/submit", response_model=QuizSubmitResponse)
async def submit_quiz(req: QuizSubmitRequest, db: Session = Depends(get_db)):
    """提交练习答案并评分"""
    today = datetime.now().strftime("%Y-%m-%d")

    if today not in _quiz_cache:
        return QuizSubmitResponse(score=0, total=10, results=[{"error": "请先获取今日练习题"}])

    cached = _quiz_cache[today]
    score = 0
    results = []

    for q in cached:
        num_str = str(q["num"])
        user_answer = req.answers.get(num_str, "").upper()
        is_correct = user_answer == q["correct"]

        if is_correct:
            score += 10

        results.append({
            "num": q["num"],
            "idiom": q["correct_idiom"],  # 要显示的成语
            "user_answer": user_answer or "未答",
            "correct_answer": f"{q['correct']}. {q['correct_idiom']}",
            "is_correct": is_correct
        })

    # 自动签到
    _learning_checkins[today] = True

    # 更新成语掌握记录
    for q in cached:
        num_str = str(q["num"])
        user_answer = req.answers.get(num_str, "").upper()
        idiom_record = db.query(Idiom).filter(Idiom.word == q["correct_idiom"]).first()
        if idiom_record:
            progress = db.query(IdiomProgress).filter(IdiomProgress.idiom_id == idiom_record.id).first()
            if not progress:
                progress = IdiomProgress(idiom_id=idiom_record.id)
                db.add(progress)
            # 确保数值字段有初始值
            if progress.practice_count is None:
                progress.practice_count = 0
            if progress.correct_count is None:
                progress.correct_count = 0
            if progress.mastery_level is None:
                progress.mastery_level = 0

            progress.practice_count += 1
            if user_answer == q["correct"]:
                progress.correct_count = (progress.correct_count or 0) + 1
                progress.mastery_level = min(5, (progress.mastery_level or 0) + 1)
            else:
                progress.mastery_level = max(0, (progress.mastery_level or 0) - 1)
            progress.last_practiced = datetime.utcnow()
            progress.learned = (progress.correct_count or 0) >= 3
    db.commit()

    return QuizSubmitResponse(score=score, total=100, results=results)


# ==================== 学习日历 ====================
@router.get("/calendar/{year}/{month}")
async def get_learning_calendar(year: int, month: int, db: Session = Depends(get_db)):
    """获取某月学习日历数据"""
    from calendar import monthrange

    today = date.today()
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])
    start_weekday = first_day.weekday()  # 0=周一

    # 加载 progress 记录
    progress_records = db.query(IdiomProgress).filter(
        IdiomProgress.learned == True
    ).all()
    practiced_dates = {
        datetime.utcnow().date().isoformat()  # placeholder
    }

    # 简单：本周有练习的天数标记为已学习
    # 实际从 IdiomProgress.last_practiced 统计
    practiced_query = db.query(IdiomProgress).filter(
        IdiomProgress.last_practiced.isnot(None)
    ).all()
    practiced_dates = {r.last_practiced.date().isoformat() for r in practiced_query}

    days = []
    # 填充空白
    for _ in range(start_weekday):
        days.append({"day": 0, "status": "empty"})

    # 填充日期
    for d in range(1, last_day.day + 1):
        day_date = date(year, month, d)
        date_str = day_date.isoformat()

        if day_date > today:
            status = "future"
        elif day_date == today:
            if date_str in practiced_dates:
                status = "checked-in"
            else:
                status = "today"
        elif date_str in practiced_dates:
            status = "checked-in"
        else:
            status = "missed"

        days.append({"day": d, "status": status})

    # 统计
    checked_count = sum(1 for d in days if d["status"] == "checked-in")
    streak = _calculate_streak(practiced_dates, today)

    return {
        "year": year,
        "month": month,
        "days": days,
        "checked_count": checked_count,
        "streak": streak,
        "total_learned": len(progress_records)
    }


def _calculate_streak(practiced_dates: set, today: date) -> int:
    """计算连续学习天数"""
    if not practiced_dates:
        return 0
    streak = 0
    for i in range(30):  # 最多回溯30天
        expected = (today - timedelta(days=i)).isoformat()
        if expected in practiced_dates:
            streak += 1
        else:
            break
    return streak


@router.post("/quiz/checkin")
async def checkin(db: Session = Depends(get_db)):
    """手动签到"""
    today = datetime.now().strftime("%Y-%m-%d")
    if today in _learning_checkins and _learning_checkins[today]:
        return {"status": "already_checked_in", "date": today}
    _learning_checkins[today] = True
    return {"status": "success", "date": today}


# ==================== 学习进度 ====================
@router.get("/progress")
async def get_progress(db: Session = Depends(get_db)):
    """获取学习进度"""
    total = db.query(Idiom).count()
    learned = db.query(IdiomProgress).filter(IdiomProgress.learned == True).count()
    streak = 0  # 简化计算
    return {"total_idioms": total, "learned": learned, "streak": streak}


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """获取统计信息"""
    total = db.query(Idiom).count()
    favorites = db.query(IdiomFavorite).count()
    return {"total_idioms": total, "favorites": favorites}


# ==================== 收藏夹 ====================
@router.post("/favorites/{idiom_id}")
async def toggle_favorite(idiom_id: int, db: Session = Depends(get_db)):
    """添加/取消收藏"""
    existing = db.query(IdiomFavorite).filter(IdiomFavorite.idiom_id == idiom_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"status": "removed", "idiom_id": idiom_id}
    else:
        favorite = IdiomFavorite(idiom_id=idiom_id)
        db.add(favorite)
        db.commit()
        return {"status": "added", "idiom_id": idiom_id}


@router.get("/favorites")
async def get_favorites(db: Session = Depends(get_db)):
    """获取收藏列表"""
    favorites = db.query(IdiomFavorite).all()
    results = []
    for f in favorites:
        idiom = db.query(Idiom).filter(Idiom.id == f.idiom_id).first()
        if idiom:
            results.append({"id": idiom.id, "word": idiom.word, "definition": idiom.definition})
    return {"favorites": results}


@router.get("/random")
async def random_idiom(db: Session = Depends(get_db)):
    """随机获取一个成语"""
    count = db.query(Idiom).count()
    if count == 0:
        return {"word": "", "definition": ""}
    random.seed()
    idiom_obj = db.query(Idiom).offset(random.randint(0, count - 1)).first()
    random.seed()
    return {"id": idiom_obj.id, "word": idiom_obj.word, "definition": idiom_obj.definition}