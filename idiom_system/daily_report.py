#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
成语日报推送系统
每天向QQ推送成语学习内容
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from idioms_data import VALID_IDIOMS

DATA_DIR = Path(__file__).parent / "data"
REPORT_FILE = DATA_DIR / "daily_report.json"
PROGRESS_FILE = DATA_DIR / "progress.json"

def ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)

def load_progress():
    """加载学习进度"""
    ensure_data_dir()
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "last_index": -1,
        "sent_ids": [],
        "exercise_count": 0,
        "last_exercise_date": None
    }

def save_progress(progress):
    """保存学习进度"""
    ensure_data_dir()
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def get_today_idioms(count=5):
    """获取今天的成语（基于日期随机但固定）"""
    progress = load_progress()
    today = datetime.now().date().isoformat()

    # 如果是新的一天，重置每日成语
    daily_key = f"daily_{today}"
    if daily_key not in progress:
        # 使用日期作为种子，确保每天的选择固定
        date_seed = int(datetime.now().strftime("%Y%m%d"))
        random.seed(date_seed)
        available = [i for i in range(len(VALID_IDIOMS)) if i not in progress["sent_ids"]]
        if len(available) < count:
            # 所有成语都学过了，重置
            available = list(range(len(VALID_IDIOMS)))
        daily_idioms = random.sample(available, min(count, len(available)))
        progress["daily_idioms"] = daily_idioms
        random.seed()  # 恢复随机种子

    return [VALID_IDIOMS[i] for i in progress.get("daily_idioms", [])]

def generate_report_message(idioms):
    """生成日报消息"""
    lines = [
        "📚 成语日报",
        "═" * 20,
        f"📅 {datetime.now().strftime('%Y年%m月%d日')}",
        "",
        "今日成语：",
    ]

    for i, idiom in enumerate(idioms, 1):
        lines.append(f"\n【{i}】{idiom['word']}")
        lines.append(f"  释义：{idiom['definition']}")
        lines.append(f"  例句：{idiom['example']}")

    lines.extend([
        "",
        "─" * 20,
        "💡 坚持学习，日积月累！"
    ])

    return "\n".join(lines)

def generate_exercise(idioms):
    """生成练习题"""
    lines = [
        "📝 成语小练习（5分钟完成）",
        "═" * 20,
        f"📅 {datetime.now().strftime('%Y年%m月%d日')}",
        "",
    ]

    for i, idiom in enumerate(idioms, 1):
        # 创建一个选词填空题
        other_idioms = random.sample([x for x in VALID_IDIOMS if x["word"] != idiom["word"]], 3)
        options = [idiom["word"]] + [x["word"] for x in other_idioms]
        random.shuffle(options)
        option_letters = ["A", "B", "C", "D"]

        lines.append(f"\n【选择题 {i}】")
        lines.append(f"请选择正确的成语填入空格：")
        lines.append(f"释义：{idiom['definition']}")
        for letter, option in zip(option_letters, options):
            lines.append(f"  {letter}. {option}")

        correct = option_letters[options.index(idiom["word"])]
        lines.append(f"\n答案：{correct}")
        lines.append(f"例句：{idiom['example']}")

    lines.extend([
        "",
        "─" * 20,
        "⏱️ 完成后请自行批改，加油！"
    ])

    return "\n".join(lines)

def send_qq_message(message, qq_id=None):
    """
    发送QQ消息
    需要配置go-cqhttp或nonebot2等QQ机器人框架
    """
    from pathlib import Path
    import json

    # 从配置文件读取QQ号
    config_file = Path(__file__).parent / "config.json"
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)
            qq_id = qq_id or config.get("qq_id", "2373241048")
    else:
        qq_id = qq_id or "2373241048"

    # go-cqhttp 的 HTTP API 地址
    API_URL = "http://127.0.0.1:5700/send_private_msg"

    try:
        import requests
        payload = {
            "user_id": qq_id,
            "message": message,
            "auto_escape": False
        }
        response = requests.post(API_URL, json=payload, timeout=10)
        return response.json()
    except Exception as e:
        return {"status": "error", "msg": str(e)}

def daily_task():
    """每日任务：推送日报"""
    progress = load_progress()
    idioms = get_today_idioms(5)

    if not idioms:
        return "没有可推送的成语了！"

    message = generate_report_message(idioms)

    # 检查是否需要生成练习（每20个不同的成语）
    sent_count = len(progress["sent_ids"])
    if sent_count > 0 and sent_count % 20 == 0:
        # 生成练习
        exercise_idioms = [VALID_IDIOMS[i] for i in progress["sent_ids"][-20:]]
        exercise_msg = generate_exercise(exercise_idioms)
        message += "\n\n" + exercise_msg

    # 更新进度
    for idiom in idioms:
        idiom_id = idiom["id"]
        if idiom_id not in progress["sent_ids"]:
            progress["sent_ids"].append(idiom_id)

    progress["last_index"] = len(progress["sent_ids"]) - 1
    save_progress(progress)

    return message

def main():
    """主函数"""
    print("📚 成语日报系统")
    print("=" * 30)

    # 生成日报
    message = daily_task()
    print("\n生成的日报：")
    print(message)

    # 发送QQ消息（取消注释并配置QQ号）
    # qq_id = "你的QQ号"
    # result = send_qq_message(message, qq_id)
    # print(f"\n发送结果: {result}")

    return message

if __name__ == "__main__":
    main()
