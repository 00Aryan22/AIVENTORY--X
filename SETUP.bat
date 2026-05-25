@echo off
title AIventory-X Setup
cd /d %~dp0

echo [1/4] Backend packages...
cd backend
pip install -r requirements.txt -q
python seed_all.py
cd ..

echo [2/4] Migrations...
alembic upgrade head

echo [3/4] Frontend packages...
cd frontend
call npm install
cd ..

echo.
echo === SETUP COMPLETE ===
echo Double-click RUN.bat to start the app.
pause
