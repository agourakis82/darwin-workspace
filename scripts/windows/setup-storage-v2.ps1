# PowerShell Script V2 - Specialized Storage Setup
# Dell Precision 5860 - Optimized for ML + Web Hosting
# Execute como Administrador

Write-Host "🖥️ Dell Precision 5860 - Storage V2 (Especializada)" -ForegroundColor Cyan
Write-Host "C: Sistema | D: Cache+Dev | E: ML/AI | F: Web+Backup" -ForegroundColor Yellow
Write-Host "=============================================" -ForegroundColor Gray

# Verificar Admin
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator"))
{
    Write-Host "❌ Execute como Administrador!" -ForegroundColor Red
    Exit
}

Write-Host "`n📊 Analisando configuração atual..." -ForegroundColor Green

# Mostrar discos atuais
Get-Disk | Format-Table Number, FriendlyName, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}}, PartitionStyle, OperationalStatus -AutoSize

# Mostrar uso atual do C:
$cDrive = Get-Volume -DriveLetter C
$cUsedGB = [math]::Round(($cDrive.Size - $cDrive.SizeRemaining)/1GB,2)
$cTotalGB = [math]::Round($cDrive.Size/1GB,2)
Write-Host "`n💾 Drive C: atual: $cUsedGB GB / $cTotalGB GB" -ForegroundColor Cyan

Write-Host "`n🎯 Nova estratégia:" -ForegroundColor Yellow
Write-Host "  C: Sistema limpo (~300GB usado)" -ForegroundColor White
Write-Host "  D: Cache + Development (SSD 1TB)" -ForegroundColor White
Write-Host "  E: ML/AI Dedicated (HDD 8TB)" -ForegroundColor White
Write-Host "  F: Web Hosting + Backup (HDD 8TB)" -ForegroundColor White

Write-Host "`n⚠️  ATENÇÃO: Formatação dos HDDs apagará TODOS os dados!" -ForegroundColor Red
$confirm = Read-Host "Digite 'CONFIRMO' para continuar"

if ($confirm -ne "CONFIRMO") {
    Write-Host "Operação cancelada." -ForegroundColor Yellow
    Exit
}

# Identificar HDDs de 8TB
$hdds = Get-Disk | Where-Object {$_.Size -gt 7TB -and $_.Size -lt 9TB -and $_.OperationalStatus -eq "Online"}

if ($hdds.Count -lt 2) {
    Write-Host "❌ Necessário 2 HDDs de 8TB" -ForegroundColor Red
    Write-Host "Encontrados: $($hdds.Count)" -ForegroundColor Yellow
    Get-Disk | Where-Object {$_.Size -gt 1TB} | Format-Table Number, FriendlyName, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}} -AutoSize
    Exit
}

# Função melhorada de formatação
function Format-SpecializedDisk {
    param(
        [int]$DiskNumber,
        [string]$DriveLetter,
        [string]$Label,
        [string]$Purpose
    )

    Write-Host "`n💾 Formatando Disco $DiskNumber → $DriveLetter : $Label" -ForegroundColor Cyan
    Write-Host "   Propósito: $Purpose" -ForegroundColor Gray

    try {
        # Limpar e inicializar
        Clear-Disk -Number $DiskNumber -RemoveData -RemoveOEM -Confirm:$false -ErrorAction SilentlyContinue
        Initialize-Disk -Number $DiskNumber -PartitionStyle GPT -ErrorAction Stop

        # Criar partição
        $partition = New-Partition -DiskNumber $DiskNumber -UseMaximumSize -DriveLetter $DriveLetter

        # Formatar com cluster otimizado
        $clusterSize = if ($Purpose -eq "ML") { 64KB } else { 4KB }
        Format-Volume -DriveLetter $DriveLetter -FileSystem NTFS -NewFileSystemLabel $Label -AllocationUnitSize $clusterSize -Confirm:$false -Force

        Write-Host "✅ $DriveLetter : formatado com sucesso!" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "❌ Erro ao formatar: $_" -ForegroundColor Red
        return $false
    }
}

# Formatar HDDs
$disk1 = $hdds[0].Number
$disk2 = $hdds[1].Number

Write-Host "`n🤖 Formatando HDD para ML/AI..." -ForegroundColor Cyan
Format-SpecializedDisk -DiskNumber $disk1 -DriveLetter "E" -Label "ML-AI" -Purpose "ML"

Write-Host "`n🌐 Formatando HDD para Web/Backup..." -ForegroundColor Cyan
Format-SpecializedDisk -DiskNumber $disk2 -DriveLetter "F" -Label "Web-Backup" -Purpose "Web"

Write-Host "`n📁 Criando estrutura especializada..." -ForegroundColor Green

# Estrutura SSD D: (Cache + Development)
$dFolders = @(
    "D:\applications\web-servers",
    "D:\applications\databases",
    "D:\applications\development",
    "D:\cache\docker-base",
    "D:\cache\redis",
    "D:\cache\temp-processing",
    "D:\active-projects\kec-biomaterials",
    "D:\active-projects\web-portfolio",
    "D:\active-projects\other-apps",
    "D:\active-projects\nginx-configs",
    "D:\jupyter-active"
)

foreach ($folder in $dFolders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}
Write-Host "✅ SSD D: (Cache + Dev) estruturado" -ForegroundColor Green

# Estrutura HDD E: (ML/AI Dedicated)
$eFolders = @(
    "E:\models\ollama",
    "E:\models\huggingface",
    "E:\models\custom-trained",
    "E:\models\tensorflow",
    "E:\models\pytorch",
    "E:\datasets\biomaterials",
    "E:\datasets\medical-imaging",
    "E:\datasets\molecular-data",
    "E:\datasets\training-sets",
    "E:\datasets\validation-sets",
    "E:\ml-experiments\kec-2.0",
    "E:\ml-experiments\darwin-training",
    "E:\ml-experiments\archived",
    "E:\ml-workspace\notebooks",
    "E:\ml-workspace\scripts",
    "E:\ml-workspace\results"
)

foreach ($folder in $eFolders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}
Write-Host "✅ HDD E: (ML/AI) estruturado" -ForegroundColor Green

# Estrutura HDD F: (Web Hosting + Backup)
$fFolders = @(
    "F:\web-hosting\websites\portfolio-pessoal",
    "F:\web-hosting\websites\darwin-demo",
    "F:\web-hosting\websites\kec-research",
    "F:\web-hosting\websites\blog-biomaterials",
    "F:\web-hosting\apis\darwin-public-api",
    "F:\web-hosting\apis\research-data-api",
    "F:\web-hosting\apis\model-serving-api",
    "F:\web-hosting\databases\mysql",
    "F:\web-hosting\databases\mongo",
    "F:\web-hosting\media",
    "F:\backups\system",
    "F:\backups\models",
    "F:\backups\code",
    "F:\backups\databases",
    "F:\archive\completed-projects",
    "F:\archive\publications",
    "F:\archive\presentations",
    "F:\mirror\models-backup",
    "F:\mirror\datasets-backup"
)

foreach ($folder in $fFolders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}
Write-Host "✅ HDD F: (Web + Backup) estruturado" -ForegroundColor Green

# Configurar Docker para usar estrutura otimizada
Write-Host "`n🐳 Configurando Docker Desktop..." -ForegroundColor Cyan

$dockerConfig = @{
    "data-root" = "D:\\cache\\docker-base"
    "storage-driver" = "overlay2"
    "log-driver" = "local"
    "log-opts" = @{
        "max-size" = "10m"
        "max-file" = "3"
    }
    "default-runtime" = "nvidia"
    "runtimes" = @{
        "nvidia" = @{
            "path" = "/usr/bin/nvidia-container-runtime"
        }
    }
    "insecure-registries" = @("localhost:5000")
    "debug" = $false
    "experimental" = $true
}

$dockerConfigPath = "$env:USERPROFILE\.docker\daemon.json"
New-Item -ItemType Directory -Force -Path (Split-Path $dockerConfigPath) | Out-Null
$dockerConfig | ConvertTo-Json -Depth 3 | Set-Content -Path $dockerConfigPath
Write-Host "✅ Docker configurado para usar D:\cache\docker-base" -ForegroundColor Green

# WSL2 otimizado para ML
Write-Host "`n⚙️ Configurando WSL2 para ML..." -ForegroundColor Cyan

$wslConfig = @"
[wsl2]
memory=48GB
processors=16
swap=16GB
swapfile=D:\\wslswap.vhd
localhostForwarding=true
guiApplications=false

# Otimizações ML
[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
networkingMode=mirrored
dnsTunneling=true
"@

$wslConfigPath = "$env:USERPROFILE\.wslconfig"
$wslConfig | Set-Content -Path $wslConfigPath
Write-Host "✅ WSL2 otimizado para ML (48GB RAM)" -ForegroundColor Green

# Criar Docker Composes especializados
Write-Host "`n📦 Criando configurações Docker..." -ForegroundColor Cyan

# Docker Compose ML
$dockerComposeML = @'
version: '3.8'

services:
  ollama-ml:
    image: ollama/ollama:latest
    container_name: ollama-ml
    runtime: nvidia
    volumes:
      - E:/models/ollama:/root/.ollama
      - D:/cache/ollama:/tmp
      - E:/datasets:/datasets:ro
    environment:
      - NVIDIA_VISIBLE_DEVICES=0
      - TMPDIR=/tmp
      - OLLAMA_HOST=0.0.0.0
    ports:
      - "11434:11434"
    restart: unless-stopped

  jupyter-ml:
    image: jupyter/tensorflow-notebook:latest
    container_name: jupyter-ml
    runtime: nvidia
    volumes:
      - D:/jupyter-active:/home/jovyan/active
      - E:/ml-workspace:/home/jovyan/ml
      - E:/models:/models
      - E:/datasets:/datasets:ro
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - GRANT_SUDO=yes
    ports:
      - "8888:8888"
    restart: unless-stopped

  redis-ml:
    image: redis:7-alpine
    container_name: redis-ml
    volumes:
      - D:/cache/redis:/data
    command: redis-server --appendonly yes
    ports:
      - "6379:6379"
    restart: unless-stopped

networks:
  ml-network:
    driver: bridge
'@

$dockerComposeML | Set-Content -Path "D:\active-projects\docker-compose.ml.yml"

# Docker Compose Web
$dockerComposeWeb = @'
version: '3.8'

services:
  nginx-web:
    image: nginx:alpine
    container_name: nginx-web
    volumes:
      - F:/web-hosting/websites:/usr/share/nginx/html
      - D:/active-projects/nginx-configs:/etc/nginx/conf.d
    ports:
      - "80:80"
      - "443:443"
    restart: unless-stopped

  mysql-web:
    image: mysql:8
    container_name: mysql-web
    volumes:
      - F:/web-hosting/databases/mysql:/var/lib/mysql
      - F:/backups/databases:/backups
    environment:
      - MYSQL_ROOT_PASSWORD=secure_web_pass_2024
    ports:
      - "3306:3306"
    restart: unless-stopped

  node-portfolio:
    image: node:20-alpine
    container_name: node-portfolio
    working_dir: /app
    volumes:
      - D:/active-projects/web-portfolio:/app
      - F:/web-hosting/node-apps:/apps
    ports:
      - "3000:3000"
    command: npm run dev
    restart: unless-stopped

networks:
  web-network:
    driver: bridge
'@

$dockerComposeWeb | Set-Content -Path "D:\active-projects\docker-compose.web.yml"
Write-Host "✅ Docker Composes criados (ML + Web)" -ForegroundColor Green

# Scripts de monitoramento especializados
Write-Host "`n📊 Criando scripts de monitoramento..." -ForegroundColor Cyan

# Script de backup ML
$backupML = @'
# Backup ML especializado
$date = Get-Date -Format "yyyyMMdd_HHmmss"
$logFile = "F:\backups\backup-ml_$date.log"

Write-Output "=== ML BACKUP $date ===" | Out-File $logFile

# Backup modelos críticos
Write-Output "Backing up critical models..." | Out-File $logFile -Append
robocopy "E:\models\custom-trained" "F:\mirror\models-backup\custom-trained" /MIR /LOG+:$logFile

# Backup experimentos KEC 2.0
robocopy "E:\ml-experiments\kec-2.0" "F:\mirror\kec-2.0-backup" /MIR /LOG+:$logFile

# Backup notebooks ativos
robocopy "D:\jupyter-active" "F:\backups\jupyter-active" /MIR /LOG+:$logFile

Write-Output "ML Backup completed at $(Get-Date)" | Out-File $logFile -Append
'@

$backupML | Set-Content -Path "D:\active-projects\backup-ml.ps1"

# Script de monitoramento
$monitorScript = @'
# Monitor especializado Dell Precision 5860
clear
Write-Host "=== DELL PRECISION 5860 MONITOR ===" -ForegroundColor Cyan
Write-Host "RTX 4000 ADA 20GB | 64GB RAM | Specialized Storage" -ForegroundColor Yellow
Write-Host "===============================================" -ForegroundColor Gray

# GPU Status
Write-Host "`n🎮 GPU RTX 4000 ADA:" -ForegroundColor Green
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    nvidia-smi --query-gpu=name,temperature.gpu,utilization.gpu,memory.used,memory.total --format=csv,noheader,nounits
} else {
    Write-Host "  nvidia-smi não encontrado" -ForegroundColor Yellow
}

# Storage especializado
Write-Host "`n💾 Storage Especializado:" -ForegroundColor Green
$volumes = Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','E','F')}
foreach ($vol in $volumes) {
    $used = [math]::Round(($vol.Size - $vol.SizeRemaining)/1GB,1)
    $total = [math]::Round($vol.Size/1GB,1)
    $percent = [math]::Round(($used/$total)*100,1)
    $purpose = switch ($vol.DriveLetter) {
        'C' { 'Sistema' }
        'D' { 'Cache+Dev' }
        'E' { 'ML/AI' }
        'F' { 'Web+Backup' }
    }
    Write-Host "  $($vol.DriveLetter): $used/$total GB ($percent%) - $purpose" -ForegroundColor White
}

# ML Models
Write-Host "`n🤖 Modelos ML:" -ForegroundColor Green
if (Test-Path "E:\models") {
    Get-ChildItem "E:\models" | ForEach-Object {
        $size = (Get-ChildItem $_.FullName -Recurse | Measure-Object -Property Length -Sum).Sum / 1GB
        Write-Host "  $($_.Name): $([math]::Round($size,1)) GB" -ForegroundColor White
    }
}

# Web Services
Write-Host "`n🌐 Web Services:" -ForegroundColor Green
if (Test-Path "F:\web-hosting\websites") {
    $websites = Get-ChildItem "F:\web-hosting\websites" -Directory
    Write-Host "  Sites: $($websites.Count)" -ForegroundColor White
    $websites | ForEach-Object { Write-Host "    - $($_.Name)" -ForegroundColor Gray }
}

# Docker Status
Write-Host "`n🐳 Docker Containers:" -ForegroundColor Green
if (Get-Command docker -ErrorAction SilentlyContinue) {
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>$null
} else {
    Write-Host "  Docker não encontrado" -ForegroundColor Yellow
}

# Memory
Write-Host "`n💾 Memória:" -ForegroundColor Green
$mem = Get-WmiObject -Class Win32_OperatingSystem
$totalGB = [math]::Round($mem.TotalVisibleMemorySize/1MB,1)
$freeGB = [math]::Round($mem.FreePhysicalMemory/1MB,1)
$usedGB = $totalGB - $freeGB
Write-Host "  RAM: $usedGB/$totalGB GB ($([math]::Round(($usedGB/$totalGB)*100,1))%)" -ForegroundColor White

Write-Host "`n🔗 Endpoints:" -ForegroundColor Green
Write-Host "  ML Jupyter: http://localhost:8888" -ForegroundColor White
Write-Host "  Ollama API: http://localhost:11434" -ForegroundColor White
Write-Host "  Web Sites: http://localhost:80" -ForegroundColor White
Write-Host "  Darwin MCP: http://localhost:3333" -ForegroundColor White
'@

$monitorScript | Set-Content -Path "D:\active-projects\monitor-specialized.ps1"

# Tarefas agendadas
Write-Host "`n📅 Configurando tarefas agendadas..." -ForegroundColor Cyan

# Backup ML diário
$taskML = "Darwin-ML-Backup"
$actionML = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-ExecutionPolicy Bypass -File `"D:\active-projects\backup-ml.ps1`""
$triggerML = New-ScheduledTaskTrigger -Daily -At 2am
$principalML = New-ScheduledTaskPrincipal -UserID "$env:USERDOMAIN\$env:USERNAME" -LogonType ServiceAccount -RunLevel Highest

Register-ScheduledTask -TaskName $taskML -Action $actionML -Trigger $triggerML -Principal $principalML -Force | Out-Null
Write-Host "✅ Backup ML agendado para 2:00 AM" -ForegroundColor Green

# Limpeza cache semanal
$taskClean = "Darwin-Cache-Cleanup"
$actionClean = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-Command `"docker system prune -f; Get-ChildItem D:\cache\temp-processing -Recurse | Remove-Item -Force -Recurse`""
$triggerClean = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 3am

Register-ScheduledTask -TaskName $taskClean -Action $actionClean -Trigger $triggerClean -Principal $principalML -Force | Out-Null
Write-Host "✅ Limpeza cache agendada para Domingo 3:00 AM" -ForegroundColor Green

# Relatório final especializado
Write-Host "`n" -NoNewline
Write-Host "================================================" -ForegroundColor Gray
Write-Host "✨ CONFIGURAÇÃO ESPECIALIZADA COMPLETA!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Gray

Write-Host "`n🎯 Estratégia Implementada:" -ForegroundColor Cyan
Write-Host "  C: Sistema limpo e otimizado" -ForegroundColor White
Write-Host "  D: Cache ultra-rápido + Development" -ForegroundColor White
Write-Host "  E: ML/AI dedicado (8TB organizadíssimo)" -ForegroundColor White
Write-Host "  F: Web hosting + Backup robusto" -ForegroundColor White

Write-Host "`n📊 Status Storage:" -ForegroundColor Cyan
Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','E','F')} |
    Format-Table DriveLetter, FileSystemLabel, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}}, @{Name="Free(TB)";Expression={[math]::Round($_.SizeRemaining/1TB,2)}} -AutoSize

Write-Host "`n🚀 Próximos Passos:" -ForegroundColor Yellow
Write-Host "1. Reinicie WSL: wsl --shutdown && wsl" -ForegroundColor White
Write-Host "2. Reinicie Docker Desktop" -ForegroundColor White
Write-Host "3. No WSL: ./migrate-storage.sh" -ForegroundColor White
Write-Host "4. Inicie ML stack: docker compose -f D:\active-projects\docker-compose.ml.yml up -d" -ForegroundColor White
Write-Host "5. Inicie Web stack: docker compose -f D:\active-projects\docker-compose.web.yml up -d" -ForegroundColor White
Write-Host "6. Monitor: D:\active-projects\monitor-specialized.ps1" -ForegroundColor White

Write-Host "`n💡 Capacidades Únicas:" -ForegroundColor Cyan
Write-Host "  🤖 8TB dedicados para ML/AI (modelos + datasets)" -ForegroundColor Gray
Write-Host "  🌐 8TB para web hosting (sites + APIs + backup)" -ForegroundColor Gray
Write-Host "  ⚡ Cache SSD para máxima performance" -ForegroundColor Gray
Write-Host "  🎯 Sistema limpo sem bloat" -ForegroundColor Gray
Write-Host "  🔄 Backup automatizado especializado" -ForegroundColor Gray

Write-Host "`n✅ Workstation preparada para ML profissional + Web hosting!" -ForegroundColor Green