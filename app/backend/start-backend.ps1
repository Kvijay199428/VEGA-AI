# AI Code Generator - Backend Launcher
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI Code Generator - Backend Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting Backend Server on PORT 9991..." -ForegroundColor Green
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Start the backend server
python -m uvicorn server:app --host 127.0.0.1 --port 9991 --reload

Read-Host "Press Enter to exit"
