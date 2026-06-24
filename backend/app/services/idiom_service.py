"""成语 AI 服务：封装 MiniMax API 调用，复用 ai_service.py 的 API 模式"""
import os
import json
import re
import httpx
from typing import Optional, List, Dict, Any

ANTHROPIC_API_KEY = "sk-cp-zN1mJ_bymmz_jr9mUWydwjuV8zIv9qqNbSJ5yUnEB1WoLwrgAbkYft9yASsX_a--SIfVECRDnuLBDQcnx7CKIH4W6bQJ0Q6cSV2sedsNZtt0kq5OJtYuFhI"
ANTHROPIC_API_URL = "https://api.minimaxi.com/anthropic/v1/messages"
ANTHROPIC_MODEL = "MiniMax-M2.7"

# 成语聊天 system prompt
IDIOM_CHAT_PROMPT = """你是一个成语学习助手，帮助用户学习中文成语。请用中文友好地回复。

【核心能力】
1. 解释成语含义、来源、用法和近义词
2. 用指定成语生成例句
3. 玩成语接龙游戏（上一个成语的最后一个字作为下一个成语的开头）
4. 进行成语练习和quiz
5. 根据用户水平调整解释深度

【接龙游戏规则】
- 我提供一个成语，你提供一个以最后一个字开头的成语
- 例如：我说"守正创新"，你可以说"新陈代谢"
- 如果一方无法接龙，说"我认输"并解释原因
- 同一个成语不能连续使用两次

【难度级别】
1 - 常见成语（如：一举两得、画蛇添足）
2 - 次常见（如：审时度势、深谋远虑）
3 - 中等（如：栉风沐雨、焚膏继晷）
4 - 较难（如：筚路蓝缕、凤兴夜寐）
5 - 高难（如：趑趄不前、俟河之清）

请用简洁有趣的方式帮助用户学习成语。"""


def fix_encoding(text):
    if not text:
        return text
    if '' in text:
        try:
            text = text.encode('raw_unicode_escape').decode('utf-8', errors='replace')
        except Exception:
            pass
    return text


def decode_unicode_escapes(text):
    if not text:
        return text
    try:
        backslash = chr(92)
        pattern_lower = backslash + backslash + r'u([0-9a-fA-F]{4})'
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


def extract_text_from_content(content):
    if not content:
        return None
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text":
                    return fix_encoding(item.get("text", ""))
    elif isinstance(content, str):
        return fix_encoding(content)
    return None


async def call_minimax(messages: List[Dict[str, str]], system: str = IDIOM_CHAT_PROMPT) -> str:
    """调用 MiniMax API，返回文本响应"""
    headers = {
        "Authorization": f"Bearer {ANTHROPIC_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": 4096,
        "system": system,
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
            return f"API错误: {response.status_code}"
        result = response.json()
        content = result.get("content", [])
        text = extract_text_from_content(content) or ""
        return decode_unicode_escapes(text)
    except httpx.TimeoutException:
        return "请求超时，请稍后重试"
    except Exception as e:
        return f"发生错误: {str(e)}"


async def chat_idiom(message: str, context: List[Dict[str, str]] = None) -> str:
    """单轮/多轮成语对话"""
    messages = []
    if context:
        messages.extend(context)
    messages.append({"role": "user", "content": message})
    return await call_minimax(messages)


async def generate_sentence(word: str) -> str:
    """用指定成语生成例句"""
    prompt = f"请用成语「{word}」造一个常用例句，要求：1) 例句生活化 2) 长度适中 3) 体现成语含义"
    messages = [{"role": "user", "content": prompt}]
    return await call_minimax(messages)


async def explain_idiom(word: str) -> str:
    """解释成语含义"""
    prompt = f"请详细解释成语「{word}」的含义、来源（如果知道）和用法"
    messages = [{"role": "user", "content": prompt}]
    return await call_minimax(messages)


async def jielong_next(last_idiom: str) -> str:
    """给出接龙的下一个成语"""
    last_char = last_idiom[-1]
    prompt = f"成语接龙：请提供一个以「{last_char}」开头的成语，不需要解释，直接说成语即可"
    messages = [{"role": "user", "content": prompt}]
    return await call_minimax(messages)


async def generate_quiz_idioms(difficulty: int = 2, count: int = 10) -> List[Dict[str, Any]]:
    """生成选择题练习"""
    prompt = f"""生成{count}道成语选择题，难度{difficulty}/5。
    请严格按以下JSON格式返回，不要有其他文字：
    [
      {{
        "word": "成语",
        "definition": "题目描述（给出释义或例句）",
        "options": ["A选项", "B选项", "C选项", "D选项"],
        "correct": "A"
      }}
    ]
    注意：options中必须包含正确答案，且4个选项都是成语，correct为A/B/C/D"""
    messages = [{"role": "user", "content": prompt}]
    result = await call_minimax(messages)
    try:
        text = result.strip()
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        return json.loads(text)
    except:
        return []