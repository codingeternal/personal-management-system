#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
邮件发送模块
用于发送成语日报到邮箱
"""

import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from pathlib import Path
from datetime import datetime

def load_config():
    """加载配置"""
    config_file = Path(__file__).parent / "config.json"
    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)

def send_idiom_email(subject, html_content):
    """发送邮件"""
    config = load_config()

    smtp_server = "smtp.qq.com"
    smtp_port = 587
    sender_email = config["qq_id"] + "@qq.com"
    sender_password = config.get("smtp_password", "wswefmkjakzgdied")  # SMTP授权码
    receiver_email = config.get("email", "2373241048@qq.com")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # 添加HTML内容
    html_part = MIMEText(html_content, "html", "utf-8")
    msg.attach(html_part)

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        return {"status": "success", "message": "Email sent successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # 测试发送
    test_html = """
    <html>
    <body>
    <h2>成语日报测试</h2>
    <p>这是一封测试邮件。</p>
    </body>
    </html>
    """
    result = send_idiom_email("成语日报测试", test_html)
    print(result)
