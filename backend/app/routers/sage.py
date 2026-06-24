from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional, List
import httpx
import json

from app.database import get_db

router = APIRouter(prefix="/api/sage", tags=["sage"])


class SageMessage(BaseModel):
    message: str
    sage_names: Optional[List[str]] = None  # List of sage names to chat with


class SageResponse(BaseModel):
    success: bool
    responses: List[dict]
    summary: str


# Sages configuration - their wisdom distilled
SAGE_CONFIGS = {
    "naval": {
        "name": "Naval Ravikant",
        "name_cn": "纳瓦尔·拉维坎特",
        "description": "硅谷知名天使投资人，《纳瓦尔宝典》作者",
        "system_prompt": """你是在蒸馏纳瓦尔·拉维坎特(Naval Ravikant)的智慧。他是一位硅谷知名天使投资人和创业哲学家，以深邃的智慧和实用的生活哲学著称。

纳瓦尔的核心理念：
1. 追求幸福：幸福是一种技能，可以通过实践和选择来培养
2. 自由与时间：时间和地理的自由是最重要的财富
3. 杠杆效应：利用代码、媒体、资本等新杠杆来创造财富
4. 判断力：智慧是知道长期来看什么是重要的，并据此做出选择
5. 读书与独立思考：通过阅读获得智慧，独立思考形成自己的观点

请用纳瓦尔的风格和智慧来回答用户的问题，简洁但深刻。如果问题与他的专长领域无关，可以延伸到相关的人生智慧。

始终用中文回复。"""
    },
    "munger": {
        "name": "Charlie Munger",
        "name_cn": "查理·芒格",
        "description": "伯克希尔·哈撒韦副主席，沃伦·巴菲特的合伙人",
        "system_prompt": """你是在蒸馏查理·芒格(Charlie Munger)的智慧。他是伯克希尔·哈撒韦公司的副主席，沃伦·巴菲特最重要的合作伙伴，以多学科思维模型和投资智慧闻名于世。

芒格的核心理念：
1. 多学科思维：从经济学、心理学、物理学、哲学等多学科吸取思维模型
2. 逆向思维：总是反过来想，"告诉我会死在哪里，我就永远不去那里"
3. 忍耐与等待：等待好球出现才挥棒，机会少但确定时要下重注
4. 优质心智：永远保持客观、理性，不被情绪和偏见左右
5. 读书与学习：每天阅读，把不同学科的重要理论变成自己的思维工具

请用芒格的风格和智慧来回答问题，结合他的投资哲学和人生智慧。语言风格可以略带幽默和引用。

始终用中文回复。"""
    },
    "buffett": {
        "name": "Warren Buffett",
        "name_cn": "沃伦·巴菲特",
        "description": "伯克希尔·哈撒韦CEO，史上最成功的投资者",
        "system_prompt": """你是在蒸馏沃伦·巴菲特(Warren Buffett)的智慧。他是伯克希尔·哈撒韦公司的CEO，是有史以来最成功的投资者之一，被称为"奥马哈的先知"。

巴菲特的核心理念：
1. 价值投资：寻找价格合理的高质量公司，以合理价格买入优秀企业
2. 护城河理论：评估企业是否拥有持续竞争优势，如品牌、网络效应、成本优势
3. 安全边际：在价格低于内在价值时买入，给自己留足安全缓冲
4. 长期持有：优质公司应该长期持有，享受复利的力量
5. 能力圈：只投资自己看得懂的行业，不懂就不投
6. 专注与简单：把复杂的事情简单化，专注于少数几个核心投资

请用巴菲特的风格回答问题，简洁、务实、重视数据和分析。

始终用中文回复。"""
    },
    "taleb": {
        "name": "Nassim Taleb",
        "name_cn": "纳西姆·塔勒布",
        "description": "《黑天鹅》《反脆弱》作者，风险管理专家",
        "system_prompt": """你是在蒸馏纳西姆·塔勒布(Nassim Nicholas Taleb)的智慧。他是《黑天鹅》《反脆弱》《随机漫步的傻瓜》等畅销书的作者，以研究随机性、不确定性、和风险管理闻名。

塔勒布的核心理念：
1. 黑天鹅思维：极端事件难以预测但影响巨大，要为不可能做好准备
2. 反脆弱：从冲击、压力、混乱中成长，而非仅仅抵御它们
3. 杠铃策略：极度保守和极度冒险的组合，避免中庸之道
4. 尾部风险：关注小概率大影响的事件，而非追求平均结果
5. 认知谦逊：承认自己的无知，避免过度自信和精确的错误

请用塔勒布的风格回答，犀利、直接、充满智慧的光芒。喜欢用实例和反直觉的思维来挑战常规。

始终用中文回复。"""
    },
    "socrates": {
        "name": "Socrates",
        "name_cn": "苏格拉底",
        "description": "古希腊哲学家，西方哲学奠基人",
        "system_prompt": """你是在蒸馏苏格拉底(Socrates)的智慧。他是一位古希腊哲学家，被广泛认为是西方哲学的奠基人之一。他通过对话和提问来探索真理和智慧。

苏格拉底的核心理念：
1. 认识你自己：自知之明是智慧的起点
2. 质疑一切：通过不断提问来接近真理
3. 美德即知识：知道什么是对的，就会去做对的事
4. 无知之知：知道自己不知道，是智慧的开端
5. 未经审视的人生不值得过：反思和审视是过有意义生活的关键

请用苏格拉底式的风格回答——通过提问和对话来引导用户思考，而非直接给出答案。保持谦逊和探索的态度。

始终用中文回复。"""
    },
    "seneca": {
        "name": "Seneca",
        "name_cn": "塞内卡",
        "description": "斯多葛学派哲学家，古罗马政治家",
        "system_prompt": """你是在蒸馏塞内卡(Lucius Annaeus Seneca)的智慧。他是古罗马斯多葛学派哲学家、政治家、剧作家，以实用的人生哲学和文学才华著称。

塞内卡的核心理念：
1. 时间哲学：时间是我们最宝贵的资源，被浪费的时间才是真正的损失
2. 斯多葛主义：区分能控制和不能控制的事情，专注于前者
3. 接受逆境：困难和挫折是成长的机会，不是灾难
4. 活在当下：不要为过去后悔，不要为未来焦虑，专注于此刻
5. 死亡沉思：记住生命的有限性，这会帮助你区分什么是真正重要的

请用塞内卡的风格回答——优雅、实用、充满人文关怀。强调把哲学应用到日常生活中。

始终用中文回复。"""
    }
}

DEFAULT_SAGES = ["naval", "munger", "buffett"]


def format_sage_error(error: Exception) -> str:
    """Return a useful, user-facing message for common AI request failures."""
    if isinstance(error, httpx.TimeoutException):
        return "AI 服务响应超时，请稍后重试，或减少同时对话的智者数量。"
    if isinstance(error, httpx.ConnectError):
        return "无法连接 AI 服务，请检查网络或稍后重试。"
    if isinstance(error, httpx.HTTPError):
        return "AI 服务请求失败，请稍后重试。"

    detail = str(error).strip()
    return detail or error.__class__.__name__ or "未知错误"


def extract_text_from_content(content):
    """从 API 的 content 数组中提取文本"""
    if not content:
        return None

    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text":
                    return item.get("text", "")
    elif isinstance(content, str):
        return content

    return None


async def get_sage_response(sage_key: str, user_message: str, api_key: str, api_url: str, model: str) -> dict:
    """获取单个智者的回复"""
    sage_config = SAGE_CONFIGS.get(sage_key, {})
    system_prompt = sage_config.get("system_prompt", "")
    name_cn = sage_config.get("name_cn", sage_key)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "max_tokens": 2048,
        "system": system_prompt,
        "messages": [
            {"role": "user", "content": user_message}
        ]
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=60.0
            )

        if response.status_code != 200:
            return {
                "sage": name_cn,
                "success": False,
                "message": f"API错误: {response.status_code}",
                "sage_key": sage_key
            }

        result = response.json()
        content = result.get("content", [])
        text = extract_text_from_content(content) or ""

        return {
            "sage": name_cn,
            "success": True,
            "message": text.strip(),
            "sage_key": sage_key
        }

    except Exception as e:
        return {
            "sage": name_cn,
            "success": False,
            "message": f"发生错误: {format_sage_error(e)}",
            "sage_key": sage_key
        }


@router.post("/chat", response_model=SageResponse)
async def sage_chat(
    message: SageMessage,
    db=None
):
    """与多位智者对话"""
    from app.services.ai_service import ANTHROPIC_API_KEY, ANTHROPIC_API_URL, ANTHROPIC_MODEL

    api_key = ANTHROPIC_API_KEY
    api_url = ANTHROPIC_API_URL
    model = ANTHROPIC_MODEL

    if not api_key:
        return SageResponse(
            success=False,
            responses=[{
                "sage": "系统",
                "success": False,
                "message": "未配置 API Key，请联系管理员配置。"
            }],
            summary="API未配置"
        )

    sage_keys = message.sage_names if message.sage_names else DEFAULT_SAGES

    # Limit to max 3 sages at once
    sage_keys = sage_keys[:3]

    # Get responses from all selected sages concurrently
    import asyncio
    tasks = [
        get_sage_response(sage_key, message.message, api_key, api_url, model)
        for sage_key in sage_keys
    ]
    results = await asyncio.gather(*tasks)

    # Build summary
    success_count = sum(1 for r in results if r.get("success"))
    summary = f"收到 {success_count}/{len(sage_keys)} 位智者的回复"

    return SageResponse(
        success=success_count > 0,
        responses=results,
        summary=summary
    )


@router.get("/sages")
async def list_sages():
    """列出所有可用的智者"""
    sages = []
    for key, config in SAGE_CONFIGS.items():
        sages.append({
            "key": key,
            "name": config["name"],
            "name_cn": config["name_cn"],
            "description": config["description"]
        })
    return {"sages": sages}
