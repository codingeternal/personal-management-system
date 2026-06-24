@echo off
chcp 65001 >nul
echo Creating scheduled task...
schtasks /delete /tn "成语日报" /f 2>nul
schtasks /create /tn "成语日报" /tr "C:\Users\lx\AppData\Local\Programs\Python\Python312\python.exe C:\Users\lx\personal-management-system\idiom_system\web_app.py --send" /sc daily /st 08:00 /f
echo Done
pause
