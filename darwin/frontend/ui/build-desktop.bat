@echo off
REM ========================================
REM DARWIN Meta-Research Brain
REM Desktop Build Script (Windows)
REM ========================================

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║  DARWIN Meta-Research Brain - Desktop Build (Windows)           ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

REM Check Node.js
where node >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo ✓ Node.js found:
node --version

REM Check Rust
where cargo >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ Rust not found!
    echo Please install Rust from https://rustup.rs/
    echo.
    echo After installing Rust, restart this script.
    pause
    exit /b 1
)

echo ✓ Rust found:
cargo --version

REM Check Visual Studio Build Tools
where cl >nul 2>&1
if errorlevel 1 (
    echo.
    echo ⚠ Visual Studio Build Tools may not be installed.
    echo If build fails, install from:
    echo https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022
    echo.
    pause
)

echo.
echo ========================================
echo Starting build process...
echo ========================================
echo.

REM Step 1: Install dependencies
echo [1/5] Installing NPM dependencies...
call npm install
if errorlevel 1 (
    echo ❌ NPM install failed!
    pause
    exit /b 1
)
echo ✓ Dependencies installed
echo.

REM Step 2: Build Next.js
echo [2/5] Building Next.js app...
call npm run build
if errorlevel 1 (
    echo ❌ Next.js build failed!
    pause
    exit /b 1
)
echo ✓ Next.js built
echo.

REM Step 3: Export static files
echo [3/5] Exporting static files...
call npm run export
if errorlevel 1 (
    echo ❌ Export failed!
    pause
    exit /b 1
)
echo ✓ Static files exported
echo.

REM Step 4: Check Tauri CLI
echo [4/5] Checking Tauri CLI...
cargo tauri --version >nul 2>&1
if errorlevel 1 (
    echo Installing Tauri CLI...
    cargo install tauri-cli
)
echo ✓ Tauri CLI ready
echo.

REM Step 5: Build Tauri app
echo [5/5] Building desktop app (this may take 10-15 minutes)...
echo.
echo Building for Windows x64...
call npm run tauri:build
if errorlevel 1 (
    echo ❌ Tauri build failed!
    echo.
    echo Common issues:
    echo   1. Missing Visual Studio Build Tools
    echo   2. Missing WebView2 Runtime
    echo   3. Rust not in PATH
    echo.
    echo Please check the error above and try again.
    pause
    exit /b 1
)

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║  ✅ Build Complete!                                              ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo Installers are located at:
echo   src-tauri\target\release\bundle\
echo.
echo Windows installers:
echo   • NSIS: src-tauri\target\release\bundle\nsis\*.exe
echo   • MSI:  src-tauri\target\release\bundle\msi\*.msi
echo.
echo Opening bundle folder...
start "" "src-tauri\target\release\bundle"
echo.
echo Press any key to exit...
pause >nul
