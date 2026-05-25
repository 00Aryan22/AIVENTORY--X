@echo off
title AIventory-X
echo Starting AIventory-X...
start "AIventory Backend" cmd /k "cd /d %~dp0backend && set FLASK_APP=run.py && flask run --host 0.0.0.0 --port 5000"
timeout /t 2 /nobreak >nul
start "AIventory Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo.
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:5173
echo.
echo Login: admin@aiventory.com / admin123
echo        staff@aiventory.com / staff123
pause
