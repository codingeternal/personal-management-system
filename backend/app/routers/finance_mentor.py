from datetime import date
from typing import Optional

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.study import LearningRecord
from app.services.ai_service import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_API_URL,
    decode_unicode_escapes,
    extract_text_from_content,
)

router = APIRouter(prefix="/api/finance-mentor", tags=["finance-mentor"])

FINANCE_MENTOR_MODEL = "minimax2.7"
COURSE_START_DATE = date(2026, 6, 23)

LESSONS = [
    {
        "day": 1,
        "title": "现金流不是利润",
        "conclusion": "利润是会计结果，现金流是企业活下去的钱。",
        "analogy": "工资到账才是真进钱包；老板口头说下月发奖金，不是今天能还房贷的钱。",
        "practice": "只看这个例子：老板说本月赚了5000元，但今天银行卡只到账1200元。请判断：现在能拿去交房租的是哪个数字？",
        "review": ["利润数字是多少？", "真正到手的现金是多少？", "如果今天要交房租，你更该看哪个数字？"],
    },
    {
        "day": 2,
        "title": "利率是资产价格的重力",
        "conclusion": "利率越高，未来的钱折回今天越不值钱，高估值资产压力越大。",
        "analogy": "同样是明年收100元，如果今天无风险收益已经很高，你愿意为这100元付的现价就会下降。",
        "practice": "只看这个例子：如果银行存款利息从5%降到2%，你会不会更愿意考虑别的投资？写一句原因。",
        "review": ["利息下降后，存钱吸引力变强还是变弱？", "为什么有人会去买股票或基金？", "这是不是保证一定赚钱？"],
    },
    {
        "day": 3,
        "title": "通胀改变钱包受力",
        "conclusion": "通胀不是一个数字，而是不同人购买力的重新分配。",
        "analogy": "菜价涨了，买菜的人多花钱，卖菜的人未必多赚钱，因为租金、油费、人工也可能涨。",
        "practice": "只看这个例子：一碗面从12元涨到15元。写出谁多花钱，谁可能多收钱。",
        "review": ["顾客的钱包发生了什么？", "面馆老板一定更赚钱吗？", "哪些成本也可能跟着涨？"],
    },
    {
        "day": 4,
        "title": "估值是预期的拥挤程度",
        "conclusion": "贵不贵不是看价格高低，而是看价格里装了多少未来好消息。",
        "analogy": "餐厅还没开业，门票已经按米其林三星卖，这就要求未来不能只好，必须非常好。",
        "practice": "只看这个例子：一家奶茶店还没开业，大家已经按“天天排队”来估价。写一句：这个价格害怕什么情况？",
        "review": ["价格里假设了什么好事？", "如果开业后没人排队，会发生什么？", "贵不贵是不是只看价格数字？"],
    },
    {
        "day": 5,
        "title": "三张表互相咬合",
        "conclusion": "利润表讲赚没赚钱，资产负债表讲家底，现金流量表讲钱有没有回来。",
        "analogy": "成绩单、家底账、银行卡流水，三份东西合起来才像一个人的真实财务状况。",
        "practice": "只看自己：工资条像利润表，银行卡余额像资产负债表，流水记录像现金流量表。各写一句它们说明什么。",
        "review": ["工资条告诉你什么？", "银行卡余额告诉你什么？", "流水记录告诉你什么？"],
    },
    {
        "day": 6,
        "title": "好公司为什么也会跌",
        "conclusion": "好公司不等于好价格，好业绩不等于超预期。",
        "analogy": "一场电影很好看，但如果票价已经贵到离谱，观众稍微失望就会觉得不值。",
        "practice": "只看这个例子：一家很好吃的店，套餐从30元涨到300元。写一句：东西好，为什么你也可能不买？",
        "review": ["好东西一定值得任何价格吗？", "价格太高时风险是什么？", "股票里的“好公司太贵”像不像这个例子？"],
    },
    {
        "day": 7,
        "title": "周复盘：用四镜片分析一条财经新闻",
        "conclusion": "财经学习真正有效的标志，是能把新闻拆成机制、风险和行动边界。",
        "analogy": "不要只看天气预报说下雨，要知道谁卖伞、谁修路、谁会迟到。",
        "practice": "只看这个假设：小区门口新开3家奶茶店。用一句话说：老奶茶店可能遇到什么变化？",
        "review": ["谁多了选择？", "谁可能被抢生意？", "你会先观察价格、客流，还是直接下结论？"],
    },
]

MENTOR_SYSTEM_PROMPT = """你是一个财经知识每日教练，使用 MiniMax 2.7 模型工作。

你的方法来自一个主题蒸馏：综合 @骑牛财叔、@小a学财经、@宇菠萝、@李一恩 的公开内容取向，但不能冒充这些博主本人，也不能声称代表他们观点。

四个分析镜片：
1. 小a学财经镜片：故事化解释复杂财经概念，先回答「这件事到底在改变谁的钱包」。
2. 宇菠萝镜片：交易纪律、散户踩坑、风险收益比、退出条件，避免把情绪当判断。
3. 李一恩镜片：宏观、行业、公司、财务、估值、催化六层拆解，不只看单点新闻。
4. 骑牛财叔镜片：反镰刀、反高收益诱惑、反伪专家话术。注意：该来源公开样本不足，只能低置信使用。

回答规则：
- 用中文，短句优先。
- 每次只讲一个核心概念。
- 不需要去其他网页找答案。只根据当前课程、用户问题和通用财经知识回答。
- 问题和练习必须简单，适合财经初学者当天完成。
- 回答要通俗。出现专业名词时，必须用一句话解释。
- 不说「必涨」「稳赚」「闭眼买」。
- 对具体标的只做学习分析、风险清单和需要核实的数据，不给买卖建议。
- 如果问题涉及最新市场、公司、政策、利率、汇率、财报，你只说明「这类问题需要最新数据核实」，不要编造实时信息，也不要引导用户去网页搜索。
- 小练习必须在当前页面内完成。不能要求用户打开网页、搜索、查股票、查公司财报或跳到其他工具。
- 练习只能使用当前课程给出的例子、假设场景，或用户已经提供的信息。

固定输出格式：

【一句话】
用一句普通人能听懂的话回答。

【通俗解释】
用生活例子解释，不超过3小段。

【专业词解释】
只列本回答出现的专业词。每个词一句话解释。没有专业词就写「今天没有必须记的新术语。」

【四镜片】
- 小A镜片：一句话
- 宇菠萝镜片：一句话
- 李一恩镜片：一句话
- 骑牛财叔镜片：一句话

【小练习】
给一个5分钟内能在当前页面完成的问题。问题必须简单，不需要任何外部资料。
"""


class MentorChatRequest(BaseModel):
    message: str
    lesson_day: Optional[int] = None


class MentorChatResponse(BaseModel):
    success: bool
    reply: str
    model: str


class LessonCompleteRequest(BaseModel):
    day: int
    title: str
    review: Optional[str] = ""
    hours: float = 0.25


def current_lesson_index() -> int:
    days = (date.today() - COURSE_START_DATE).days
    if days < 0:
        return 0
    return days % len(LESSONS)


def lesson_prompt(lesson: dict) -> str:
    review_questions = "\n".join(f"{i + 1}. {q}" for i, q in enumerate(lesson["review"]))
    return f"""今日财经日课：{lesson['title']}

一句话结论：{lesson['conclusion']}
生活化解释：{lesson['analogy']}
今日练习：{lesson['practice']}
3句复盘：
{review_questions}
"""


def normalize_minimax_text(text: str) -> str:
    text = decode_unicode_escapes(text or "")
    try:
        if any(marker in text for marker in ("Ã", "Â", "â", "ç", "å", "è", "é")):
            repaired = text.encode("latin1").decode("utf-8")
            original_cjk = sum(1 for char in text if "\u4e00" <= char <= "\u9fff")
            repaired_cjk = sum(1 for char in repaired if "\u4e00" <= char <= "\u9fff")
            if repaired_cjk > original_cjk:
                return repaired
    except UnicodeError:
        pass
    return text


def clean_mentor_reply(text: str) -> str:
    text = normalize_minimax_text(text)
    replacements = {
        "\ufeff": "",
        "\u200b": "",
        "\u200c": "",
        "\u200d": "",
        "\u00a0": " ",
        "```markdown": "",
        "```json": "",
        "```": "",
        "**": "",
        "###": "",
        "##": "",
        "||": "",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)

    import re

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"[•●◆◇▪▫◦]+", "-", text)
    text = re.sub(r"(?m)^\s*[-—_=]{3,}\s*$", "", text)
    text = re.sub(r"[-—_=]{4,}", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()

    sections = ["一句话", "通俗解释", "专业词解释", "四镜片", "小练习"]
    for section in sections:
        text = re.sub(rf"(?<!\n)【{section}】", f"\n\n【{section}】", text)
        text = re.sub(rf"^\s*{section}[:：]\s*", f"【{section}】\n", text, flags=re.MULTILINE)

    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        return "【一句话】\n今天先记住一个简单原则：财经判断要先看钱从哪里来、到哪里去。\n\n【小练习】\n用一句话说清楚今天这件事影响了谁的钱包。"
    return text


@router.get("/today")
def today_lesson():
    lesson = LESSONS[current_lesson_index()]
    return {
        "model": FINANCE_MENTOR_MODEL,
        "start_date": COURSE_START_DATE.isoformat(),
        "lesson": lesson,
    }


@router.get("/lessons")
def list_lessons():
    return {
        "model": FINANCE_MENTOR_MODEL,
        "lessons": LESSONS,
    }


@router.post("/chat", response_model=MentorChatResponse)
async def chat(request: MentorChatRequest):
    if not ANTHROPIC_API_KEY:
        return MentorChatResponse(success=False, reply="未配置 MiniMax API Key。", model=FINANCE_MENTOR_MODEL)

    lesson = None
    if request.lesson_day:
        lesson = next((item for item in LESSONS if item["day"] == request.lesson_day), None)
    if lesson is None:
        lesson = LESSONS[current_lesson_index()]

    user_message = f"{lesson_prompt(lesson)}\n用户问题：{request.message}"

    headers = {
        "Authorization": f"Bearer {ANTHROPIC_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": FINANCE_MENTOR_MODEL,
        "max_tokens": 4096,
        "system": MENTOR_SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": user_message}],
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                ANTHROPIC_API_URL,
                headers=headers,
                json=payload,
                timeout=90.0,
            )
        if response.status_code != 200:
            return MentorChatResponse(
                success=False,
                reply=f"MiniMax API 调用失败：{response.status_code} - {response.text[:300]}",
                model=FINANCE_MENTOR_MODEL,
            )
        text = clean_mentor_reply(extract_text_from_content(response.json().get("content", [])) or "")
        return MentorChatResponse(success=True, reply=text.strip() or "MiniMax 没有返回内容。", model=FINANCE_MENTOR_MODEL)
    except httpx.TimeoutException:
        return MentorChatResponse(success=False, reply="MiniMax 响应超时，请稍后重试。", model=FINANCE_MENTOR_MODEL)
    except Exception as exc:
        return MentorChatResponse(success=False, reply=f"请求失败：{exc}", model=FINANCE_MENTOR_MODEL)


@router.post("/complete")
def complete_lesson(request: LessonCompleteRequest, db: Session = Depends(get_db)):
    record = LearningRecord(
        date=date.today(),
        hours=request.hours,
        content=f"财经日课 Day {request.day}：{request.title}",
        analysis="使用四镜片完成财经知识训练：故事化解释、交易纪律、链条研究、反镰刀风险识别。",
        summary=request.review or "已完成今日财经日课。",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"success": True, "record_id": record.id}
