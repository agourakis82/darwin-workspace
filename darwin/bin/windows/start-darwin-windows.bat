@echo off
REM Script para iniciar DARWIN no WSL automaticamente no Windows

echo ========================================
echo DARWIN Auto-Start (WSL)
echo ========================================
echo.

REM Iniciar WSL e executar script de startup
wsl -d Ubuntu -u agourakis82 bash /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-darwin-wsl.sh

echo.
echo DARWIN iniciado no WSL!
echo Acesse: http://localhost:8091
echo.
