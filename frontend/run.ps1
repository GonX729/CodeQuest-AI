# CodeQuest AI - Frontend Startup Script
# ========================================
# This script installs dependencies and starts the Vite development server

Write-Host "🎨 Starting CodeQuest AI Frontend..." -ForegroundColor Cyan
Write-Host ""

# Check if node_modules exists
if (-Not (Test-Path ".\node_modules")) {
    Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
    npm install
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
        Write-Host "Make sure Node.js 18+ is installed" -ForegroundColor Yellow
        exit 1
    }
    
    Write-Host "✅ Dependencies installed" -ForegroundColor Green
    Write-Host ""
}

# Check if .env file exists
if (-Not (Test-Path ".\.env")) {
    Write-Host "⚠️  .env file not found!" -ForegroundColor Yellow
    Write-Host "Creating .env from .env.example..." -ForegroundColor Cyan
    
    if (Test-Path ".\.env.example") {
        Copy-Item ".\.env.example" ".\.env"
        Write-Host "✅ .env file created with default configuration" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "⚠️  .env.example not found, using defaults" -ForegroundColor Yellow
        Write-Host ""
    }
}

# Start the development server
Write-Host ""
Write-Host "🌟 Starting Vite development server..." -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Frontend URL: http://localhost:5173" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "⚠️  Make sure the backend is running on http://localhost:8000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Run Vite
npm run dev

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Server failed to start!" -ForegroundColor Red
    Write-Host "Check the error messages above for details" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Cyan
    Write-Host "  1. Port 5173 already in use - stop other Vite servers" -ForegroundColor White
    Write-Host "  2. Missing dependencies - delete node_modules and run script again" -ForegroundColor White
    Write-Host "  3. Node version too old - update to Node.js 18+" -ForegroundColor White
    Write-Host ""
    Write-Host "See README.md for troubleshooting tips" -ForegroundColor Cyan
    exit 1
}
