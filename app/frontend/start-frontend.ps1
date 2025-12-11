# AI Code Generator - Frontend Launcher
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI Code Generator - Frontend Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend URL: http://localhost:9991" -ForegroundColor Yellow
Write-Host "Frontend URL: http://localhost:9992" -ForegroundColor Green
Write-Host ""
Write-Host "Opening browser in 3 seconds..." -ForegroundColor Magenta
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Open browser after delay
Start-Sleep -Seconds 3
Start-Process "http://localhost:9992"

# Start the React dev server
Write-Host "Starting React Dev Server..." -ForegroundColor Green
npm start

Read-Host "Press Enter to exit"
