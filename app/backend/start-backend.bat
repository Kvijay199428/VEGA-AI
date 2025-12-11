@echo off
echo ========================================
echo   AI Code Generator - Backend Launcher
echo ========================================
echo.
echo Starting Backend Server on PORT 9991...
echo.

cd /d "%~dp0"
python -m uvicorn server:app --host 127.0.0.1 --port 9991 --reload

pause
