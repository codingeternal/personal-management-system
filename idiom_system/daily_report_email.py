#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
成语日报+习题推送系统
- 每天推送5个成语（含释义和例句）
- 每天推送10道选择题
- 用户回复答案后自动评分
"""

import json
import random
import smtplib
import re
from datetime import datetime
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from idioms_data import IDIOMS, get_idiom_count

DATA_DIR = Path(__file__).parent / "data"
PROGRESS_FILE = DATA_DIR / "progress.json"
ANSWERS_FILE = DATA_DIR / "answers.json"

def ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)

def load_config():
    config_file = Path(__file__).parent / "config.json"
    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)

def load_progress():
    ensure_data_dir()
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"sent_ids": [], "daily_idioms": [], "exercise_ids": [], "scores": []}

def save_progress(progress):
    ensure_data_dir()
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def load_answers():
    ensure_data_dir()
    if ANSWERS_FILE.exists():
        with open(ANSWERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_answers(answers):
    ensure_data_dir()
    with open(ANSWERS_FILE, "w", encoding="utf-8") as f:
        json.dump(answers, f, ensure_ascii=False, indent=2)

def get_today_idioms(count=5):
    """获取今天的成语"""
    progress = load_progress()
    today = datetime.now().date().isoformat()
    key = f"idioms_{today}"

    if key not in progress:
        date_seed = int(datetime.now().strftime("%Y%m%d"))
        random.seed(date_seed)
        available = [i for i in range(len(IDIOMS)) if i not in progress["sent_ids"]]
        if len(available) < count:
            available = list(range(len(IDIOMS)))
        progress[key] = random.sample(available, min(count, len(available)))
        save_progress(progress)
        random.seed()

    return [IDIOMS[i] for i in progress.get(key, [])]

def get_today_exercise(count=10):
    """获取今天的练习题"""
    progress = load_progress()
    today = datetime.now().date().isoformat()
    key = f"exercise_{today}"

    if key not in progress:
        date_seed = int(datetime.now().strftime("%Y%m%d")) + 1000
        random.seed(date_seed)
        available = list(range(len(IDIOMS)))
        progress[key] = random.sample(available, min(count, len(available)))
        save_progress(progress)
        random.seed()

    return [IDIOMS[i] for i in progress.get(key, [])]

def generate_idiom_section(idioms):
    """生成成语学习部分"""
    html = '<h2>📚 今日成语</h2>'
    for i, idiom in enumerate(idioms, 1):
        html += f'''
        <div class="idiom">
            <div class="word">{i}. {idiom['word']}</div>
            <div class="def"><strong>释义：</strong>{idiom['definition']}</div>
            <div class="example"><strong>例句：</strong>{idiom['example']}</div>
        </div>
        '''
    return html

def generate_exercise_section(idioms, exercise_key):
    """生成习题部分"""
    html = '<h2>📝 今日练习（10道题）</h2>'
    html += f'<p><strong>请回复你选择的答案（如：1A 2B 3C 4D...）</strong></p>'
    html += '<form method="post" action="auto_score">'

    questions = []
    for i, idiom in enumerate(idioms, 1):
        # 生成干扰选项
        other_idioms = random.sample([x for x in IDIOMS if x["word"] != idiom["word"]], 3)
        options = [idiom["word"]] + [x["word"] for x in other_idioms]
        random.shuffle(options)
        correct_letter = ["A", "B", "C", "D"][options.index(idiom["word"])]

        questions.append({
            "num": i,
            "definition": idiom["definition"],
            "options": options,
            "correct": correct_letter
        })

        html += f'''
        <div class="question">
            <p class="num"><strong>第{i}题</strong> 选词填空：</p>
            <p class="def">{idiom['definition']}</p>
            <div class="options">
        '''
        for letter, opt in zip(["A", "B", "C", "D"], options):
            html += f'<div class="option">{letter}. {opt}</div>'

        html += '</div></div>'

    # 保存问题和答案
    answers_data = load_answers()
    answers_data[exercise_key] = questions
    save_answers(answers_data)

    html += '<div class="submit">'
    html += f'<p>请将答案发送回复到本邮件，系统自动评分！</p>'
    html += '<p style="color:#666;">格式示例：1A 2B 3C 4D 5A 6B 7C 8D 9A 10B</p>'
    html += '</div>'

    return html, questions

def generate_html_report(idioms, exercise_idioms):
    """生成完整HTML日报"""
    today = datetime.now().strftime("%Y年%m月%d日")
    exercise_key = f"exercise_{datetime.now().date().isoformat()}"

    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: "Microsoft YaHei", Arial, sans-serif; max-width: 700px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px; }}
            .title {{ font-size: 24px; margin: 0; }}
            .date {{ opacity: 0.9; margin-top: 5px; }}
            .section {{ background: white; padding: 15px; margin: 15px 0; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
            .idiom {{ border-left: 4px solid #667eea; padding: 12px; margin: 10px 0; background: #f8f9fa; border-radius: 0 8px 8px 0; }}
            .word {{ font-size: 18px; font-weight: bold; color: #333; margin-bottom: 5px; }}
            .def {{ color: #555; margin: 3px 0; }}
            .example {{ color: #777; font-style: italic; margin-top: 5px; }}
            .question {{ background: #fff3cd; border: 2px solid #ffc107; padding: 15px; margin: 15px 0; border-radius: 10px; }}
            .num {{ font-weight: bold; color: #856404; margin-bottom: 5px; }}
            .def {{ color: #333; margin: 5px 0; }}
            .options {{ margin: 8px 0 8px 20px; }}
            .option {{ margin: 5px 0; }}
            .submit {{ background: #d4edda; border: 2px solid #28a745; padding: 15px; border-radius: 10px; text-align: center; margin: 20px 0; }}
            .footer {{ text-align: center; color: #999; margin-top: 30px; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1 class="title">📚 成语日报 + 练习</h1>
            <p class="date">{today}</p>
        </div>
    '''

    html += '<div class="section">' + generate_idiom_section(idioms) + '</div>'

    exercise_html, questions = generate_exercise_section(exercise_idioms, exercise_key)
    html += '<div class="section">' + exercise_html + '</div>'

    html += f'''
        <div class="footer">
            <p>📌 回复格式：1A 2B 3C 4D 5A 6B 7C 8D 9A 10B</p>
            <p>系统自动评分，请务必保存好答案！</p>
        </div>
    </body>
    </html>
    '''
    return html, exercise_key

def send_email(subject, html_content):
    config = load_config()

    smtp_server = "smtp.qq.com"
    smtp_port = 587
    sender_email = config["qq_id"] + "@qq.com"
    sender_password = config.get("smtp_password", "wswefmkjakzgdied")
    receiver_email = config.get("email", "2373241048@qq.com")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def grade_exercise(answer_str, exercise_key):
    """评分答案"""
    answers_data = load_answers()
    questions = answers_data.get(exercise_key, [])

    if not questions:
        return None, "未找到今日习题"

    # 解析用户答案
    user_answers = {}
    parts = re.findall(r'(\d+)([A-Da-d])', answer_str)
    for num, letter in parts:
        user_answers[int(num)] = letter.upper()

    # 评分
    correct = 0
    results = []
    for q in questions:
        num = q["num"]
        correct_ans = q["correct"]
        user_ans = user_answers.get(num, "")

        is_correct = user_ans == correct_ans
        if is_correct:
            correct += 1

        idiom = IDIOMS[q["num"] - 1] if q["num"] <= len(IDIOMS) else IDIOMS[0]

        results.append({
            "num": num,
            "correct": correct_ans,
            "user": user_ans or "未答",
            "is_correct": is_correct,
            "word": idiom["word"]
        })

    score = int(correct / len(questions) * 100)
    return score, results

def generate_score_report(score, results, exercise_key):
    """生成评分报告"""
    today = datetime.now().strftime("%Y年%m月%d日")

    passed = "🎉 恭喜及格！" if score >= 60 else "💪 继续加油！"

    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: "Microsoft YaHei", Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 25px; border-radius: 10px; text-align: center; }}
            .score {{ font-size: 60px; font-weight: bold; margin: 10px 0; }}
            .result {{ background: #d4edda; border-radius: 10px; padding: 15px; margin: 20px 0; }}
            .item {{ padding: 8px; margin: 5px 0; border-radius: 5px; }}
            .correct {{ background: #d4edda; border-left: 4px solid #28a745; }}
            .wrong {{ background: #f8d7da; border-left: 4px solid #dc3545; }}
            .footer {{ text-align: center; color: #999; margin-top: 20px; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 成语练习评分报告</h1>
            <p>{today}</p>
            <div class="score">{score}分</div>
            <p>{passed}</p>
        </div>

        <div class="result">
            <h3>📋 答案详情</h3>
    '''

    for r in results:
        status_class = "correct" if r["is_correct"] else "wrong"
        status_icon = "✅" if r["is_correct"] else "❌"
        html += f'''
            <div class="item {status_class}">
                <strong>第{r['num']}题</strong> {status_icon}
                你的答案：{r['user']} | 正确答案：{r['correct']}
                <br><small>成语：{r['word']}</small>
            </div>
        '''

    html += f'''
        </div>
        <p><strong>本次得分：{score}/100</strong></p>
        <p>继续保持，每日学习！</p>
        <div class="footer">
            <p>明天同一时间继续学习新成语</p>
        </div>
    </body>
    </html>
    '''
    return html

def daily_task():
    """每日任务"""
    progress = load_progress()

    # 获取今天的成语和习题
    idioms = get_today_idioms(5)
    exercise_idioms = get_today_exercise(10)

    if not idioms:
        return "没有可推送的成语了！"

    # 生成日报
    html_content, exercise_key = generate_html_report(idioms, exercise_idioms)
    subject = f"📚 成语日报+练习 | {datetime.now().strftime('%m月%d日')} | 答案自动评分"

    # 更新进度
    today = datetime.now().date().isoformat()
    idioms_key = f"idioms_{today}"
    if idioms_key in progress:
        for i in progress[idioms_key]:
            if i not in progress["sent_ids"]:
                progress["sent_ids"].append(i)
    save_progress(progress)

    # 发送邮件
    result = send_email(subject, html_content)
    return result

def handle_reply(answer_str):
    """处理用户回复，自动评分"""
    exercise_key = f"exercise_{datetime.now().date().isoformat()}"
    score, results = grade_exercise(answer_str, exercise_key)

    if score is None:
        return "未找到今日习题，请先完成每日练习。"

    report_html = generate_score_report(score, results, exercise_key)
    subject = f"📊 评分报告 | 得分{score}分"

    # 保存成绩
    progress = load_progress()
    progress["scores"].append({
        "date": datetime.now().date().isoformat(),
        "score": score
    })
    save_progress(progress)

    send_email(subject, report_html)
    return f"评分完成！得分：{score}/100"

def main():
    print("=" * 50)
    print("   成语日报+练习推送系统")
    print("=" * 50)

    result = daily_task()
    print(f"\n发送结果: {result}")

    return result

if __name__ == "__main__":
    main()
