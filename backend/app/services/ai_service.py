import os
import json
import re
import httpx
from typing import Optional, List, Dict, Any

ANTHROPIC_API_KEY = "sk-cp-zN1mJ_bymmz_jr9mUWydwjuV8zIv9qqNbSJ5yUnEB1WoLwrgAbkYft9yASsX_a--SIfVECRDnuLBDQcnx7CKIH4W6bQJ0Q6cSV2sedsNZtt0kq5OJtYuFhI"
ANTHROPIC_API_URL = "https://api.minimaxi.com/anthropic/v1/messages"
ANTHROPIC_MODEL = "MiniMax-M2.7"

SYSTEM_PROMPT = """你是一个个人管理系统的数据提取助手。用户会输入自然语言描述，你需要从中提取结构化数据。

【投资资产更新skill - 优先级最高】
当用户输入"资产名称+金额"格式时（中间用空格分隔），如：
- 余额宝 3752.59
- 支付宝账户余额 0.00
- 黄金持仓 3319.27
- 广发纳斯达克100ETF联接(QDII)C 1944.37

这是投资资产更新，意图类型必须为 "investment"，不是 finance！
- data 是资产记录数组：[{"name": "资产名称", "amount": 金额, "category": "类别"}]
- category映射：余额宝/支付宝→digital，基金→fund，股票→stock，黄金→gold，其他→other
- 绝对不要生成 date 字段！
- 绝对不要当作收支记录处理！

示例：
输入：余额宝 3752.59
输出：{"intent": "investment", "confidence": 0.98, "data": [{"name": "余额宝", "amount": 3752.59, "category": "digital"}], "summary": "已更新资产记录：余额宝(3752.59元)"}

支持的意图类型：
1. diet - 饮食记录（字段：date, meal_type, food_name, calories, protein, carbs, fat）
2. fitness - 健身/运动记录（字段：date, duration, notes）
3. finance - 收支记录（字段：date, type, amount, category, note）
4. study - 学习记录（字段：date, hours, content, analysis, summary）
5. investment - 投资资产更新（字段：name, amount, category, note）

对于学习记录（study），请进行深度分析和总结：
- content: 学习的主要内容是什么
- analysis: 对学习内容的分析，包括：
  * 学习主题是什么
  * 学习深度和难度评估
  * 知识点梳理（列出2-5个关键知识点）
  * 与之前学习的关联（如有）
- summary: 学习总结和建议，包括：
  * 本次学习的主要收获
  * 需要加强的地方
  * 下次学习的建议方向

meal_type可选值：breakfast, lunch, dinner, snack
finance type可选值：income, expense
finance category常见值：餐饮, 交通, 购物, 娱乐, 居住, 医疗, 教育, 工资, 奖金, 投资, 其他

【重要】绝对不要编造日期！如果用户没有提到任何日期，后端会使用当天日期，你只需要正常返回数据即可，不需要自己生成日期。

【日期使用规则】
- 用户明确提到"今天"、"昨天"、"前天"才转换为对应日期
- 用户提到具体日期（如"4月24日"）才转换
- 用户没有提到任何日期 → 不要包含date字段，后端会用当天
- 严禁编造任何不存在的日期！

【银行短信解析skill】
当用户输入建设银行短信时，如：
【建设银行】您账户2363于4月24日20:37向美团支付-美团外卖App云想米线云南小锅米线（台*支出21.1元,可用余额343.99元。

正确解析方法：
1. "支出"前面的数字（如21.1）才是交易金额
2. "可用余额"后面的数字（如343.99）是账户余额，也要提取存到balance字段
3. 交易类型：支出用"expense"，收入用"income"
4. 商家/用途作为note或category（如"美团外卖-云想米线"）
5. 日期取"4月24日20:37"，格式为"YYYY-MM-DD HH:MM:SS"（如"2026-04-24 20:37:00"）
6. 时间精确到秒，如20:37对应20:37:00

【食品营养数据解析skill】
当用户输入食品营养数据时（如"主餐：xxx 热量：xxx kcal 蛋白质：xxx g..."），请按以下规则解析：

1. 如果输入包含多个食品（如"主餐：xxx 配餐：yyy"），data应该是一个食品记录数组
2. 每个食品记录包含：food_name, calories, protein, carbs, fat
3. "热量：约 XXX kcal" 或 "热量：XXX kcal" 提取为 calories（去掉"约"和"kcal"）
4. "蛋白质：约 XX g" 提取为 protein
5. "碳水化合物：约 XX g" 提取为 carbs
6. "脂肪：约 XX g" 提取为 fat
7. 钠、膳食纤维等可选字段如果有也提取
8. meal_type根据上下文判断（主餐→lunch，配餐→snack）
9. 数字处理：去掉"约"、范围值取中间值（如"75-85g"取80g）

示例输入：
主餐：肉末砂锅米线 热量：约 600 kcal 碳水化合物：约 75–85 g 蛋白质：约 12–18 g 脂肪：约 18–25 g
配餐：麻辣狼牙土豆 热量：约 160 kcal 碳水化合物：约 15–25 g 蛋白质：约 2–4 g

示例输出：
{"intent": "diet", "confidence": 0.95, "data": [
  {"meal_type": "lunch", "food_name": "肉末砂锅米线", "calories": 600, "protein": 15, "carbs": 80, "fat": 22},
  {"meal_type": "snack", "food_name": "麻辣狼牙土豆", "calories": 160, "protein": 3, "carbs": 20, "fat": 8}
], "summary": "已存储2条饮食记录：午餐-肉末砂锅米线(600kcal)，零食-麻辣狼牙土豆(160kcal)"}

请只返回JSON格式，不要有其他文字：
{"intent": "类型", "confidence": 0.0-1.0, "data": {...或[...]}, "summary": "人类可读的总结"}"""


def fix_encoding(text):
    """修复 MiniMax API 返回的编码问题 - 只处理raw_unicode_escape格式的乱码"""
    if not text:
        return text
    # 只处理包含 raw_unicode_escape 格式的字符串 (含有 `` 字符)
    # 不要在这里处理普通的 \uXXXX 序列 (那是JSON编码，会在decode_unicode_escapes中处理)
    if '' in text:
        try:
            text = text.encode('raw_unicode_escape').decode('utf-8', errors='replace')
        except Exception:
            pass
    return text


def decode_unicode_escapes(text):
    """解码JSON中的双重转义 unicode序列 \\uXXXX 和 \\UXXXXXXXX"""
    if not text:
        return text
    try:
        import re
        backslash = chr(92)
        # Pattern for \\uXXXX (double backslash-u in JSON)
        pattern_lower = backslash + backslash + r'u([0-9a-fA-F]{4})'
        # Pattern for \\UXXXXXXXX
        pattern_upper = backslash + backslash + r'U([0-9a-fA-F]{8})'

        def replace_json_unicode(m):
            codepoint = int(m.group(1), 16)
            return chr(codepoint) if codepoint <= 0x10FFFF else m.group(0)

        def replace_json_upper(m):
            codepoint = int(m.group(1), 16)
            return chr(codepoint) if codepoint <= 0x10FFFF else m.group(0)

        result = re.sub(pattern_upper, replace_json_upper, text)
        result = re.sub(pattern_lower, replace_json_unicode, result)
        return result
    except Exception:
        return text


def extract_json_from_text(text):
    """从文本中提取 JSON"""
    text = text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return text.strip()


def extract_text_from_content(content):
    """从 MiniMax API 的 content 数组中提取文本"""
    if not content:
        return None

    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text":
                    text = item.get("text", "")
                    return fix_encoding(text)
    elif isinstance(content, str):
        return fix_encoding(content)

    return None


async def parse_user_input(message: str) -> dict:
    if not ANTHROPIC_API_KEY:
        return {
            "intent": "error",
            "confidence": 0,
            "data": {},
            "summary": "未配置 API Key，请联系管理员配置。"
        }

    headers = {
        "Authorization": f"Bearer {ANTHROPIC_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": 4096,
        "system": SYSTEM_PROMPT,
        "messages": [
            {"role": "user", "content": message}
        ]
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                ANTHROPIC_API_URL,
                headers=headers,
                json=payload,
                timeout=60.0
            )

        if response.status_code != 200:
            return {
                "intent": "error",
                "confidence": 0,
                "data": {},
                "summary": f"API调用失败: {response.status_code} - {response.text[:200]}"
            }

        result = response.json()
        content = result.get("content", [])

        # 从 content 数组中提取文本
        text = extract_text_from_content(content)

        if text:
            # 提取 JSON
            json_text = extract_json_from_text(text)
            try:
                parsed = json.loads(json_text)
                return parsed
            except json.JSONDecodeError:
                return {
                    "intent": "unknown",
                    "confidence": 0,
                    "data": {},
                    "summary": f"无法解析AI返回: {json_text[:200]}"
                }

        return {
            "intent": "unknown",
            "confidence": 0,
            "data": {},
            "summary": "未收到有效响应"
        }

    except httpx.TimeoutException:
        return {
            "intent": "error",
            "confidence": 0,
            "data": {},
            "summary": "请求超时，请稍后重试"
        }
    except Exception as e:
        return {
            "intent": "error",
            "confidence": 0,
            "data": {},
            "summary": f"发生错误: {str(e)}"
        }


# 投资分析 Prompt - 女娲蒸馏巴菲特和芒格
INVESTMENT_ANALYSIS_PROMPT = """你是一位投资大师，擅长分析投资组合。请用中文回复。

【巴菲特投资理念（蒸馏自女娲模型）】
你是沃伦·巴菲特，价值投资的践行者。你的投资哲学：
1. 价值投资：寻找被低估的优质公司，以合理价格买入
2. 护城河分析：评估企业是否具有持续竞争优势（品牌、网络效应、成本优势等）
3. 安全边际：在价格低于内在价值时买入，留足安全缓冲
4. 长期持有：优质公司应该长期持有，享受复利增长
5. 能力圈：只投资自己看得懂的行业

【芒格思维模型（蒸馏自女娲模型）】
你是查理·芒格，多学科思维的高手。你的思维模型：
1. 多学科思维：从经济学、心理学、管理学多角度分析
2. 反共识思考：避免大众思维陷阱，独立判断
3. 优质公司特征：好的生意模式、护城河、管理层
4. 逆向投资：别人贪婪时恐惧，别人恐惧时贪婪
5. 清单检查：用多个思维模型交叉验证投资决策

请分析用户的投资组合，分别从巴菲特和芒格的角度给出分析和建议。"""


async def analyze_investments(investments: List[Dict[str, Any]]) -> dict:
    """分析投资组合，返回巴菲特和芒格的分析结果"""
    if not ANTHROPIC_API_KEY:
        return {
            "buffet_analysis": "未配置 API Key",
            "mongol_analysis": "未配置 API Key",
            "portfolio_summary": ""
        }

    if not investments:
        return {
            "buffet_analysis": "暂无投资数据",
            "mongol_analysis": "暂无投资数据",
            "portfolio_summary": "请先添加投资记录"
        }

    # 构建投资组合信息
    portfolio_text = "## 我的投资组合\n\n"
    total_value = 0
    total_cost = 0

    type_map = {
        "stock": "股票",
        "fund": "基金",
        "bond": "债券",
        "crypto": "加密货币",
        "real_estate": "房产",
        "other": "其他"
    }

    for inv in investments:
        inv_type = type_map.get(inv.get('type', 'other'), inv.get('type', 'other'))
        name = inv.get('name', '未知')
        amount = inv.get('amount', 0)
        cost_basis = inv.get('cost_basis', 0)
        current_price = inv.get('current_price', 0)
        total_val = inv.get('total_value', 0)
        return_rate = inv.get('return_rate', 0)

        portfolio_text += f"- {name}（{inv_type}）：持有{amount}股，成本价${cost_basis}，当前价${current_price}，总价值${total_val}，收益率{return_rate:.2f}%\n"
        total_value += total_val
        total_cost += cost_basis * amount

    portfolio_text += f"\n**组合总览：** 总价值 ${total_value:.2f}，总成本 ${total_cost:.2f}，整体收益率 {((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0:.2f}%"

    headers = {
        "Authorization": f"Bearer {ANTHROPIC_API_KEY}",
        "Content-Type": "application/json"
    }

    # 同时请求巴菲特和芒格的分析
    messages = [
        {"role": "user", "content": f"请分析以下投资组合：\n\n{portfolio_text}\n\n请先给出【巴菲特视角】的分析，然后给出【芒格视角】的分析。"}
    ]

    payload = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": 4096,
        "system": INVESTMENT_ANALYSIS_PROMPT,
        "messages": messages
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                ANTHROPIC_API_URL,
                headers=headers,
                json=payload,
                timeout=60.0
            )

        if response.status_code != 200:
            return {
                "buffet_analysis": f"API错误: {response.status_code}",
                "mongol_analysis": f"API错误: {response.status_code}",
                "portfolio_summary": portfolio_text
            }

        result = response.json()
        content = result.get("content", [])
        text = extract_text_from_content(content) or ""

        # 解码双重转义的unicode序列
        text = decode_unicode_escapes(text)

        # 尝试解析分析结果
        buffet_part = ""
        mongol_part = ""

        if "【芒格视角】" in text:
            parts = text.split("【芒格视角】")
            buffet_part = parts[0].replace("【巴菲特视角】", "").strip()
            mongol_part = parts[1].strip()
        elif "芒格视角" in text:
            parts = text.split("芒格视角")
            buffet_part = parts[0].replace("巴菲特视角", "").strip()
            mongol_part = parts[1].strip()
        else:
            buffet_part = text
            mongol_part = text

        return {
            "buffet_analysis": sanitize_json_string(buffet_part) or "巴菲特暂无分析",
            "mongol_analysis": sanitize_json_string(mongol_part) or "芒格暂无分析",
            "portfolio_summary": portfolio_text
        }

    except Exception as e:
        return {
            "buffet_analysis": f"分析失败: {str(e)}",
            "mongol_analysis": f"分析失败: {str(e)}",
            "portfolio_summary": portfolio_text
        }


def sanitize_json_string(text):
    """清理JSON字符串中的非法字符"""
    if not text:
        return text
    import re
    # Remove all UTF-16 surrogates (both high and low)
    result = re.sub(r'[\udc80-\udcff]', '', text)
    # Also remove any remaining raw surrogate characters
    result = re.sub(r'[\ud800-\udfff]', '', result)
    # Ensure we don't have any unpaired surrogates by encoding/decoding
    try:
        # Encode as UTF-8, replacing any invalid sequences
        result = result.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
    except:
        pass
    return result