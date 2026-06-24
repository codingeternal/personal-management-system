#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
成语日报系统配置工具
用于设置QQ号等配置信息
"""

import json
from pathlib import Path

CONFIG_FILE = Path(__file__).parent / "config.json"

def load_config():
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "qq_id": "",
        "qq_password": "",
        "bot_qq": "",
        "push_time": "08:00",
        "idioms_per_day": 5
    }

def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def main():
    print("=" * 40)
    print("   成语日报系统配置")
    print("=" * 40)

    config = load_config()

    print("\n请输入以下信息（直接回车保持原值）：\n")

    # 接收消息的QQ号
    qq_id = input(f"你的QQ号 [当前: {config['qq_id'] or '未设置'}]: ").strip()
    if qq_id:
        config["qq_id"] = qq_id

    # 机器人QQ号
    bot_qq = input(f"机器人QQ号 [当前: {config['bot_qq'] or '未设置'}]: ").strip()
    if bot_qq:
        config["bot_qq"] = bot_qq

    # 每日推送时间
    push_time = input(f"推送时间 [当前: {config['push_time']}]: ").strip()
    if push_time:
        config["push_time"] = push_time

    # 每日成语数量
    idioms_per_day = input(f"每日成语数量 [当前: {config['idioms_per_day']}]: ").strip()
    if idioms_per_day and idioms_per_day.isdigit():
        config["idioms_per_day"] = int(idioms_per_day)

    save_config(config)

    print("\n" + "=" * 40)
    print("配置已保存！")
    print("=" * 40)
    print("\n下一步：")
    print("1. 配置 go-cqhttp（见 gocq_setup.md）")
    print("2. 运行: python daily_report.py 测试")

if __name__ == "__main__":
    main()
