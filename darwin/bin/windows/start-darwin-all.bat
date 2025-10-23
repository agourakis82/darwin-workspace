@echo off
REM ========================================
REM DARWIN Meta-Research Brain
REM Auto-Start Script - All Services
REM ========================================

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║  DARWIN Meta-Research Brain - Auto-Start                        ║
echo ║  🧠 Scientific Discovery Platform                                ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

REM Check if WSL is available
wsl --list >nul 2>&1
if errorlevel 1 (
    echo ❌ WSL not found! Please install WSL first.
    pause
    exit /b 1
)

echo [Step 1/4] Starting Backend API...
start /min "DARWIN Backend" wsl -d Ubuntu bash /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-darwin-wsl.sh
echo ✓ Backend starting...
timeout /t 15 /nobreak >nul

echo.
echo [Step 2/4] Starting Frontend Next.js...
start /min "DARWIN Frontend" wsl -d Ubuntu bash -c "cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui && npm start -- --hostname 0.0.0.0 --port 3000"
echo ✓ Frontend starting...
timeout /t 10 /nobreak >nul

echo.
echo [Step 3/4] Starting Cloudflare Tunnel...
start /min "DARWIN Tunnel" wsl -d Ubuntu cloudflared tunnel --config /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/cloudflare-tunnel-config.yml run darwin
echo ✓ Tunnel starting...
timeout /t 5 /nobreak >nul

echo.
echo [Step 4/4] Verifying services...
timeout /t 10 /nobreak >nul

REM Check backend health
wsl curl -s http://localhost:8091/health >nul 2>&1
if errorlevel 1 (
    echo ⚠ Backend may still be starting...
) else (
    echo ✓ Backend is healthy
)

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║  ✅ DARWIN is starting!                                          ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo Services started in background:
echo   • Backend API:  http://localhost:8091
echo   • Frontend UI:  http://localhost:3000
echo   • API Docs:     http://localhost:8091/docs
echo   • Health Check: http://localhost:8091/health
echo.
echo Cloudflare Tunnel is active.
echo Your public URLs (if configured):
echo   • https://darwin.YOUR-DOMAIN.com
echo   • https://darwin-api.YOUR-DOMAIN.com
echo.
echo Opening frontend in browser in 5 seconds...
timeout /t 5 /nobreak >nul
start http://localhost:3000
echo.
echo Press any key to close this window...
pause >nul
