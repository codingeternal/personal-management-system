@echo off
chcp 65001 >nul
schtasks /create /tn "成语日报" /tr "C:\Users\lx\AppData\Local\Programs\Python\Python312\python.exe C:\Users\lx\personal-management-system\idiom_system\daily_report_email.py" /sc daily /st 08:00 /f
echo.
echo 任务创建完成！
pause
