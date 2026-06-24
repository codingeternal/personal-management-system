#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
成语学习网页答题系统
Flask Web应用
"""

import json
import random
import smtplib
from datetime import datetime, timedelta
from pathlib import Path
from functools import wraps

from flask import Flask, request, render_template_string, redirect, url_for, session
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from idioms_data import IDIOMS, get_idiom_count

app = Flask(__name__)
app.secret_key = 'idiom_secret_key_2024'

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

def load_config():
    config_file = Path(__file__).parent / "config.json"
    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)

def load_progress():
    pf = DATA_DIR / "progress.json"
    if pf.exists():
        with open(pf, "r", encoding="utf-8") as f:
            data = json.load(f)
            # 确保旧数据有checkins字段
            if "checkins" not in data:
                data["checkins"] = []
            return data
    return {"sent_ids": [], "scores": [], "checkins": []}

def save_progress(progress):
    with open(DATA_DIR / "progress.json", "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def get_today_exercise(seed=None):
    """获取今日练习"""
    if seed is None:
        seed = int(datetime.now().strftime("%Y%m%d"))

    random.seed(seed)
    exercise_ids = random.sample(range(len(IDIOMS)), 10)
    random.seed()

    questions = []
    for idx, i in enumerate(exercise_ids, 1):
        idiom = IDIOMS[i]
        other_idioms = random.sample([x for x in IDIOMS if x["word"] != idiom["word"]], 3)
        options = [idiom["word"]] + [x["word"] for x in other_idioms]
        random.shuffle(options)
        correct_letter = ["A", "B", "C", "D"][options.index(idiom["word"])]

        questions.append({
            "num": idx,
            "word": idiom["word"],
            "definition": idiom["definition"],
            "example": idiom["example"],
            "options": options,
            "correct": correct_letter
        })

    return questions

def get_cached_or_refresh_questions():
    """获取题目，日期变化时自动刷新"""
    today = datetime.now().strftime("%Y%m%d")
    cache_file = DATA_DIR / f"exercise_{today}.json"
    if cache_file.exists():
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)
    # 生成新题目
    questions = get_today_exercise()
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)
    return questions

TODAY_QUESTIONS = get_cached_or_refresh_questions()

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>成语练习 - 第{{ num }}题</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: "Microsoft YaHei", Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 700px; margin: 0 auto; }
        .header { background: white; padding: 20px; border-radius: 15px 15px 0 0; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
        .header h1 { color: #333; font-size: 24px; }
        .progress { color: #666; margin-top: 10px; }
        .progress-bar { width: 100%; height: 8px; background: #e0e0e0; border-radius: 4px; margin-top: 10px; }
        .progress-fill { height: 100%; background: linear-gradient(90deg, #667eea, #764ba2); border-radius: 4px; transition: width 0.3s; }
        .card { background: white; padding: 30px; border-radius: 0 0 15px 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
        .question-num { color: #667eea; font-size: 14px; font-weight: bold; }
        .question-text { font-size: 18px; color: #333; margin: 15px 0; line-height: 1.8; }
        .options { list-style: none; }
        .option { padding: 15px 20px; margin: 10px 0; background: #f8f9fa; border: 2px solid #e0e0e0; border-radius: 10px; cursor: pointer; transition: all 0.3s; font-size: 16px; }
        .option:hover { border-color: #667eea; background: #f0f0ff; }
        .option.selected { border-color: #667eea; background: #667eea; color: white; }
        .btn { display: block; width: 100%; padding: 15px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 10px; font-size: 18px; cursor: pointer; margin-top: 20px; }
        .btn:hover { opacity: 0.9; }
        .btn:disabled { background: #ccc; cursor: not-allowed; }
        .example { background: #fff3cd; padding: 10px 15px; border-radius: 8px; margin-top: 15px; color: #856404; font-size: 14px; }
        .hidden { display: none; }
        .result-card { text-align: center; }
        .score { font-size: 80px; font-weight: bold; background: linear-gradient(135deg, #667eea, #764ba2); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .score-label { font-size: 24px; color: #666; margin: 10px 0; }
        .passed { color: #28a745; font-size: 20px; }
        .failed { color: #dc3545; font-size: 20px; }
        .result-detail { text-align: left; margin-top: 20px; }
        .result-item { padding: 10px; margin: 5px 0; border-radius: 8px; }
        .correct-item { background: #d4edda; border-left: 4px solid #28a745; }
        .wrong-item { background: #f8d7da; border-left: 4px solid #dc3545; }
        .home-btn { display: inline-block; padding: 10px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 8px; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 成语练习</h1>
            <a href="/calendar" style="color: white; text-decoration: none; font-size: 14px;">📅 查看日历</a>
            <div class="progress">
                <span>第 {{ num }} / 10 题</span>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {{ (num|int / 10 * 100) }}%"></div>
                </div>
            </div>
        </div>
        <div class="card">
            {% if not finished %}
            <p class="question-num">第 {{ num }} 题</p>
            <p class="question-text">{{ definition }}</p>
            <ul class="options">
                {% for opt in options %}
                <li class="option" onclick="selectOption('{{ loop.index0 }}', this)">{{ ['A', 'B', 'C', 'D'][loop.index0] }}. {{ opt }}</li>
                {% endfor %}
            </ul>
            <input type="hidden" id="selected" value="">
            <button class="btn" id="nextBtn" onclick="nextQuestion()" disabled>下一题</button>
            {% else %}
            <div class="result-card">
                <h2>练习完成！</h2>
                <div class="score">{{ score }}</div>
                <div class="score-label">分</div>
                <p class="{{ 'passed' if score >= 60 else 'failed' }}">
                    {{ '🎉 恭喜及格！' if score >= 60 else '💪 继续加油！' }}
                </p>
                <div class="result-detail">
                    <h3>答案解析：</h3>
                    {% for r in results %}
                    <div class="result-item {{ 'correct-item' if r.correct else 'wrong-item' }}">
                        <strong>第{{ r.num }}题</strong> {{ '✅' if r.correct else '❌' }}
                        <br>正确答案：{{ r.answer }}
                        <br><small>成语：{{ r.word }}</small>
                    </div>
                    {% endfor %}
                </div>
                <a href="/" class="home-btn">明天再来</a>
                <a href="/calendar" class="home-btn" style="background: #28a745;">查看日历</a>
            </div>
            {% endif %}
        </div>
    </div>
    <script>
        let currentNum = {{ num }};
        let userAnswers = {{ user_answers | tojson }};

        function selectOption(index, el) {
            document.querySelectorAll('.option').forEach(o => o.classList.remove('selected'));
            el.classList.add('selected');
            document.getElementById('selected').value = index;
            document.getElementById('nextBtn').disabled = false;
        }

        function nextQuestion() {
            const selected = document.getElementById('selected').value;
            if (selected === '') return;

            const letters = ['A', 'B', 'C', 'D'];
            userAnswers[currentNum] = letters[parseInt(selected)];

            if (currentNum < 10) {
                currentNum++;
                const answersStr = JSON.stringify(userAnswers);
                window.location.href = '?q=' + currentNum + '&a=' + encodeURIComponent(answersStr);
            } else {
                const answersStr = JSON.stringify(userAnswers);
                window.location.href = '/result?a=' + encodeURIComponent(answersStr);
            }
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    """首页 - 重定向到第一题"""
    return redirect(url_for('question', q=1))

@app.route('/question')
def question():
    """答题页面"""
    questions = get_cached_or_refresh_questions()
    q_num = int(request.args.get('q', 1))
    answers_str = request.args.get('a', '{}')
    user_answers = json.loads(answers_str)

    if q_num > 10:
        return redirect(url_for('result', a=answers_str))

    q = questions[q_num - 1]

    correct_answers = {}
    for i, qq in enumerate(questions, 1):
        correct_answers[i] = qq['correct']

    return render_template_string(
        HTML_TEMPLATE,
        num=q_num,
        definition=q['definition'],
        options=q['options'],
        correct_answers={},  # 不在答题时传递答案
        finished=False,
        user_answers=user_answers
    )

@app.route('/result')
def result():
    """结果页面"""
    questions = get_cached_or_refresh_questions()
    submit = request.args.get('submit')
    answers_str = request.args.get('a', '{}')
    user_answers = json.loads(answers_str)

    correct_answers = {i: q['correct'] for i, q in enumerate(questions, 1)}

    score = 0
    results = []
    for i, q in enumerate(questions, 1):
        user_ans = user_answers.get(str(i), '')
        is_correct = user_ans == q['correct']
        if is_correct:
            score += 10

        results.append({
            'num': i,
            'word': q['word'],
            'answer': q['correct'],
            'user': user_ans or '未答',
            'correct': is_correct
        })

    # 保存成绩并自动签到
    progress = load_progress()
    progress['scores'].append({
        'date': datetime.now().strftime('%Y-%m-%d'),
        'score': score
    })
    # 自动签到
    today = datetime.now().strftime("%Y-%m-%d")
    if not is_checked_in(today, progress):
        checkins = progress.get("checkins", [])
        checkins.append({"date": today, "completed": True})
        progress["checkins"] = checkins
    save_progress(progress)

    correct_answers_json = {}
    for i, q in enumerate(questions, 1):
        correct_answers_json[i] = q['correct']

    return render_template_string(
        HTML_TEMPLATE,
        num=10,
        definition='',
        options=[],
        correct_answers=correct_answers_json,
        finished=True,
        score=score,
        results=results,
        user_answers=user_answers
    )

def get_checkin_dates(progress):
    """获取已签到日期集合"""
    return {c["date"] for c in progress.get("checkins", [])}

def is_checked_in(date_str, progress):
    """检查指定日期是否已签到"""
    return date_str in get_checkin_dates(progress)

def can_checkin_today(progress):
    """检查今天是否可以签到"""
    today = datetime.now().strftime("%Y-%m-%d")
    return not is_checked_in(today, progress)

def get_streak(progress):
    """计算连续签到天数"""
    checkins = progress.get("checkins", [])
    if not checkins:
        return 0
    dates = sorted([c["date"] for c in checkins], reverse=True)
    streak = 0
    today = datetime.now().date()
    for i, date_str in enumerate(dates):
        expected = (today - timedelta(days=i)).isoformat()
        if date_str == expected:
            streak += 1
        else:
            break
    return streak

def get_month_calendar(year, month):
    """获取月历数据"""
    from calendar import monthrange, Calendar
    from datetime import date, timedelta

    today = datetime.now().date()
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])
    start_weekday = first_day.weekday()  # 0=周一, 6=周日

    progress = load_progress()
    checked_dates = get_checkin_dates(progress)

    cal = Calendar()
    days = []

    # 填充空白
    for _ in range(start_weekday):
        days.append({"day": 0, "status": "empty"})

    # 填充日期
    for d in cal.itermonthdays(year, month):
        if d == 0:
            continue
        day_date = date(year, month, d)
        date_str = day_date.isoformat()

        if day_date > today:
            status = "future"
        elif day_date == today:
            if date_str in checked_dates:
                status = "checked-in"
            else:
                status = "today"
        elif date_str in checked_dates:
            status = "checked-in"
        else:
            status = "missed"

        days.append({"day": d, "status": status})

    return {
        "year": year,
        "month": month,
        "days": days,
        "checked_count": sum(1 for d in days if d["status"] == "checked-in"),
        "streak": get_streak(progress)
    }

CALENDAR_CSS = '''
.calendar-container { max-width: 400px; margin: 20px auto; background: white; border-radius: 15px; padding: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
.calendar-nav { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.calendar-nav .nav-btn { padding: 8px 15px; background: #f0f0ff; color: #667eea; text-decoration: none; border-radius: 8px; font-size: 14px; }
.calendar-nav .nav-btn:hover { background: #667eea; color: white; }
.calendar-nav .current-month { font-size: 20px; font-weight: bold; color: #333; }
.calendar-weekdays { display: grid; grid-template-columns: repeat(7, 1fr); text-align: center; margin-bottom: 10px; }
.weekday { color: #999; font-size: 12px; padding: 8px 0; }
.calendar-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 5px; }
.calendar-day { aspect-ratio: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 10px; font-size: 14px; position: relative; background: #f8f9fa; }
.calendar-day.empty { background: transparent; }
.calendar-day.future { color: #ccc; }
.calendar-day.today { background: #fff3cd; border: 2px solid #ffc107; }
.calendar-day.checked-in { background: #d4edda; color: #155724; }
.calendar-day.missed { background: #f8d7da; color: #721c24; }
.calendar-day .check-mark { font-size: 18px; font-weight: bold; }
.checkin-btn { margin-top: 4px; padding: 4px 10px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 12px; font-size: 11px; cursor: pointer; }
.checkin-btn:hover { opacity: 0.9; }
.checkin-btn:disabled { background: #ccc; cursor: not-allowed; }
.calendar-summary { margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 10px; text-align: center; }
.calendar-summary .highlight { color: #667eea; font-weight: bold; font-size: 18px; }
.home-link { display: block; text-align: center; padding: 10px; color: #667eea; text-decoration: none; margin-top: 15px; }
'''

CALENDAR_HTML = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>签到日历</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: "Microsoft YaHei", Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        {{ css }}
    </style>
</head>
<body>
    <div class="calendar-container">
        <div class="calendar-nav">
            <a href="/calendar?y={{ prev_year }}&m={{ prev_month }}" class="nav-btn">&lt; 上月</a>
            <span class="current-month">{{ year }}年{{ month }}月</span>
            <a href="/calendar?y={{ next_year }}&m={{ next_month }}" class="nav-btn">下月 &gt;</a>
        </div>
        <div class="calendar-weekdays">
            <div class="weekday">一</div><div class="weekday">二</div><div class="weekday">三</div>
            <div class="weekday">四</div><div class="weekday">五</div><div class="weekday">六</div><div class="weekday">日</div>
        </div>
        <div class="calendar-grid">
            {% for day in days %}
            <div class="calendar-day {{ day.status }}">
                {% if day.day > 0 %}
                <span class="day-number">{{ day.day }}</span>
                {% if day.status == 'checked-in' %}
                    <span class="check-mark">&#10003;</span>
                {% elif day.status == 'today' %}
                    <button class="checkin-btn" onclick="doCheckin()">签到</button>
                {% endif %}
                {% endif %}
            </div>
            {% endfor %}
        </div>
        <div class="calendar-summary">
            <p>本月签到: <span class="highlight">{{ checked_count }}</span> 天</p>
            <p>连续签到: <span class="highlight">{{ streak }}</span> 天</p>
        </div>
        <a href="/" class="home-link">返回答题</a>
    </div>
    <script>
        function doCheckin() {
            const btn = document.querySelector('.checkin-btn');
            if (btn) btn.disabled = true;
            fetch('/checkin', { method: 'POST' })
                .then(r => r.json())
                .then(d => { if (d.status === 'success') location.reload(); else alert(d.message); })
                .catch(() => alert('签到失败'));
        }
    </script>
</body>
</html>
'''

@app.route('/calendar')
def calendar():
    """签到日历页面"""
    from datetime import date
    today = datetime.now().date()
    try:
        year = int(request.args.get('y', today.year))
        month = int(request.args.get('m', today.month))
    except:
        year, month = today.year, today.month

    # 限制只能看前后1个月
    prev_year, prev_month = month - 1 if month > 1 else 12, month - 1 if month > 1 else year - 1
    next_year, next_month = month + 1 if month < 12 else 1, month + 1 if month < 12 else year + 1

    cal_data = get_month_calendar(year, month)

    html = CALENDAR_HTML.replace('{{ css }}', CALENDAR_CSS)
    return render_template_string(
        html,
        year=year, month=month,
        prev_year=prev_year, prev_month=prev_month,
        next_year=next_year, next_month=next_month,
        days=cal_data["days"],
        checked_count=cal_data["checked_count"],
        streak=cal_data["streak"]
    )

@app.route('/checkin', methods=['POST'])
def checkin():
    """执行签到"""
    progress = load_progress()
    today = datetime.now().strftime("%Y-%m-%d")

    if is_checked_in(today, progress):
        return {"status": "error", "message": "今天已签到"}

    progress["checkins"].append({"date": today, "completed": True})
    save_progress(progress)
    return {"status": "success", "message": "签到成功"}

def get_local_ip():
    """获取本机IP"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def send_daily_email():
    """发送日报邮件"""
    config = load_config()
    today = datetime.now().strftime("%Y年%m月%d日")

    # 获取本机IP
    ip = get_local_ip()
    exercise_url = f"http://{ip}:5000"

    subject = f"📚 成语日报+练习 | {today} | 点击答题"

    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: "Microsoft YaHei", Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 15px; text-align: center; }}
            .title {{ font-size: 28px; margin: 0; }}
            .content {{ background: white; padding: 25px; border-radius: 0 0 15px 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }}
            .btn {{ display: inline-block; padding: 15px 40px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; text-decoration: none; border-radius: 25px; font-size: 18px; margin: 20px 0; }}
            .btn:hover {{ opacity: 0.9; }}
            .info {{ background: #f8f9fa; padding: 15px; border-radius: 10px; margin: 15px 0; }}
            .footer {{ text-align: center; color: #999; margin-top: 20px; font-size: 12px; }}
            .idiom-list {{ margin: 15px 0; }}
            .idiom-item {{ padding: 10px; border-left: 3px solid #667eea; margin: 8px 0; background: #f8f9fa; }}
            .word {{ font-weight: bold; color: #333; }}
            .def {{ color: #666; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1 class="title">📚 成语日报</h1>
            <p>{today}</p>
        </div>
        <div class="content">
            <h2>📝 今日练习</h2>
            <p>共10道选择题，点击下方按钮在浏览器中答题</p>

            <div style="text-align: center;">
                <a href="{exercise_url}" class="btn">开始答题 ✍️</a>
            </div>

            <div class="info">
                <p><strong>📌 重要提示：</strong></p>
                <p>• 点击按钮在浏览器中答题</p>
                <p>• 答题后立即显示分数和解析</p>
                <p>• 请使用同一设备答题</p>
            </div>

            <h3>📚 今日成语预览</h3>
            <div class="idiom-list">
    '''

    # 添加今日成语预览
    today_key = datetime.now().strftime("%Y%m%d")
    random.seed(int(today_key))
    preview_ids = random.sample(range(len(IDIOMS)), 5)
    random.seed()

    for i in preview_ids:
        idiom = IDIOMS[i]
        html += f'''
                <div class="idiom-item">
                    <div class="word">{idiom['word']}</div>
                    <div class="def">{idiom['definition'][:50]}...</div>
                </div>
        '''

    html += '''
            </div>
        </div>
        <div class="footer">
            <p>每日08:00自动发送 | 成语学习系统</p>
        </div>
    </body>
    </html>
    '''

    smtp_server = "smtp.qq.com"
    smtp_port = 587
    sender_email = config["qq_id"] + "@qq.com"
    sender_password = config.get("smtp_password", "wswefmkjakzgdied")
    receiver_email = config.get("email", "2373241048@qq.com")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.attach(MIMEText(html, "html", "utf-8"))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--send":
        # 发送邮件模式
        print("Sending daily email...")
        result = send_daily_email()
        print(f"Result: {result}")
    else:
        # 启动Web服务器
        print("=" * 50)
        print("   成语学习网页答题系统")
        print("=" * 50)
        ip = get_local_ip()
        print(f"\n答题地址: http://{ip}:5000")
        print(f"本地地址: http://127.0.0.1:5000")
        print("\n启动服务器...")
        app.run(host="0.0.0.0", port=5000, debug=False)
