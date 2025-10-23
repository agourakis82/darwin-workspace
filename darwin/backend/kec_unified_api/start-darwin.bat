@echo off
REM Darwin Backend - Windows Autostart Script
REM Este script inicia o Darwin no WSL automaticamente

echo ===================================
echo Darwin Autostart - Windows
echo ===================================
echo.

REM Verificar se WSL esta disponivel
wsl --list >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: WSL nao esta instalado ou disponivel
    pause
    exit /b 1
)

echo Iniciando Darwin no WSL...
echo.

REM Iniciar Darwin no WSL
wsl -d Ubuntu bash -c "cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api && ./start-darwin-autostart.sh"

if %errorlevel% equ 0 (
    echo.
    echo ===================================
    echo Darwin iniciado com sucesso!
    echo ===================================
    echo.
    echo Acesse: http://localhost:8091/health
    echo.
    timeout /t 5
) else (
    echo.
    echo ERRO ao iniciar Darwin
    echo Verifique os logs em /tmp/darwin_autostart_*.log
    echo.
    pause
)
