# 成语日报邮件推送系统

## 配置信息

| 项目 | 值 |
|------|-----|
| 发送邮箱 | 2373241048@qq.com |
| 接收邮箱 | 2373241048@qq.com |
| SMTP端口 | 587 |
| 每日推送 | 5个成语 |
| 推送时间 | 每天08:00 |

## 文件说明

| 文件 | 说明 |
|------|------|
| daily_report_email.py | 邮件推送主程序 |
| send_email.py | 邮件发送模块 |
| idioms_data.py | 成语数据库（80个） |
| config.json | 配置文件 |
| data/progress.json | 学习进度（自动生成） |

## 手动发送测试

```bash
cd C:\Users\lx\personal-management-system\idiom_system
python daily_report_email.py
```

## 设置每日自动推送

### Windows 任务计划程序

1. 打开「任务计划程序」
2. 创建基本任务
3. 名称：成语日报
4. 触发器：每天 08:00
5. 操作：
   - 程序：python.exe 完整路径
   - 参数：`C:\Users\lx\personal-management-system\idiom_system\daily_report_email.py`
6. 完成

### 或使用定时任务脚本

```bash
# 创建一个定时任务（每天8点执行）
schtasks /create /tn "成语日报" /tr "python.exe C:\Users\lx\personal-management-system\idiom_system\daily_report_email.py" /sc daily /st 08:00
```

## 功能说明

- 每日发送5个成语（含释义和例句）
- HTML格式邮件，美观易读
- 每20个不同成语自动附带一份练习
- 练习包含选择题，5分钟可完成

## 检查邮件

如果未收到邮件，请检查：
1. 垃圾邮件文件夹
2. 邮箱是否开启SMTP服务
