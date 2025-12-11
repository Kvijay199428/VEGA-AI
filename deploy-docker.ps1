# VEGA SOL - Docker Quick Start Script
# Run this script to deploy VEGA SOL in Docker

Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "  VEGA SOL - Docker Deployment" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "Checking Docker..." -ForegroundColor Yellow
$dockerRunning = docker info 2>$null
if (-not $dockerRunning) {
    Write-Host "❌ Error: Docker is not running!" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again." -ForegroundColor Red
    exit 1
}
Write-Host "✅ Docker is running" -ForegroundColor Green
Write-Host ""

# Stop existing containers
Write-Host "Stopping existing containers (if any)..." -ForegroundColor Yellow
docker-compose down 2>$null
Write-Host ""

# Build and start containers
Write-Host "Building and starting containers..." -ForegroundColor Yellow
Write-Host "This may take a few minutes on first run..." -ForegroundColor Gray
docker-compose up -d --build

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "=" * 60 -ForegroundColor Green
    Write-Host "  ✅ VEGA SOL Successfully Deployed!" -ForegroundColor Green
    Write-Host "=" * 60 -ForegroundColor Green
    Write-Host ""
    Write-Host "Access your application at:" -ForegroundColor Cyan
    Write-Host "  🌐 Frontend: http://localhost:2808" -ForegroundColor White
    Write-Host "  🔧 Backend API: http://localhost:9991" -ForegroundColor White
    Write-Host "  📚 API Docs: http://localhost:9991/docs" -ForegroundColor White
    Write-Host ""
    Write-Host "Useful commands:" -ForegroundColor Cyan
    Write-Host "  View logs:    docker-compose logs -f" -ForegroundColor Gray
    Write-Host "  Stop:         docker-compose down" -ForegroundColor Gray
    Write-Host "  Restart:      docker-compose restart" -ForegroundColor Gray
    Write-Host ""
    
    # Wait a bit for containers to start
    Write-Host "Waiting for services to start..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    
    # Check container status
    Write-Host ""
    Write-Host "Container Status:" -ForegroundColor Cyan
    docker-compose ps
    
    Write-Host ""
    Write-Host "Opening application in browser..." -ForegroundColor Yellow
    Start-Sleep -Seconds 2
    Start-Process "http://localhost:2808"
    
} else {
    Write-Host ""
    Write-Host "❌ Deployment failed!" -ForegroundColor Red
    Write-Host "Check the error messages above." -ForegroundColor Red
    Write-Host ""
    Write-Host "For help, see DOCKER_DEPLOY.md" -ForegroundColor Yellow
}
