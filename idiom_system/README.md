# 成语日报推送系统

## 功能

| 任务 | 状态 |
|------|------|
| PDF转Word | ✅ `5年国考5年省考成语.docx` |
| 邮件日报推送 | ✅ 已配置 2373241048@qq.com |
| 成语释义例句 | ✅ 80个成语 |
| 20词一练习 | ✅ 自动生成 |

## 快速开始

```bash
cd C:\Users\lx\personal-management-system\idiom_system
python daily_report_email.py
```

## 设置每日自动推送

用 Windows 任务计划程序设置每天 08:00 执行 `daily_report_email.py`

## 邮件效果预览

日报邮件包含：
- 美观的HTML格式
- 每日5个成语
- 每个成语有释义和例句
- 学习进度显示
- 每20词附带练习题
