@echo off
REM ========================================
REM DARWIN Meta-Research Brain
REM Stop All Services Script
REM ========================================

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║  DARWIN Meta-Research Brain - Stop Services                     ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

echo Stopping all DARWIN services...
echo.

REM Stop Backend
echo [1/3] Stopping Backend API...
wsl pkill -f "uvicorn app.main" 2>nul
echo ✓ Backend stopped

REM Stop Frontend
echo [2/3] Stopping Frontend...
wsl pkill -f "next start" 2>nul
wsl pkill -f "npm.*start" 2>nul
echo ✓ Frontend stopped

REM Stop Cloudflare Tunnel
echo [3/3] Stopping Cloudflare Tunnel...
wsl pkill -f "cloudflared tunnel" 2>nul
echo ✓ Tunnel stopped

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║  ✅ All DARWIN services stopped                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
pause
