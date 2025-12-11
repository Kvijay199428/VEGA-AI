@echo off
echo ========================================
echo   AI Code Generator - Frontend Launcher
echo ========================================
echo.
echo Backend URL: http://localhost:9991
echo Frontend URL: http://localhost:9992
echo.
echo Opening browser in 3 seconds...
echo.

cd /d "%~dp0"

timeout /t 3 /nobreak >nul
start "" http://localhost:9992

echo Starting React Dev Server...
npm start

pause
