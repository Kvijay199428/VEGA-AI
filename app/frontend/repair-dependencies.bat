@echo off
echo ============================================
echo   Frontend Dependency Repair Tool
echo ============================================
echo.
echo This will:
echo   1. Delete node_modules and package-lock.json
echo   2. Reinstall all dependencies
echo.
echo This may take 2-3 minutes...
echo.
pause

cd /d "%~dp0frontend"

echo Removing old dependencies...
if exist node_modules rmdir /s /q node_modules
if exist package-lock.json del /q package-lock.json

echo.
echo Installing fresh dependencies...
npm install --legacy-peer-deps

echo.
echo ============================================
echo   Repair Complete!
echo ============================================
echo.
echo You can now run: start-frontend.bat
echo.
pause
