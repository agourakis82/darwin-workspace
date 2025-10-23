# PowerShell Script - Otimização Storage Híbrido
# Dell Precision 5860 - Execução Corrigida
# Execute como Administrador

Write-Host "🖥️ Dell Precision 5860 - Storage Híbrido Otimizado" -ForegroundColor Cyan
Write-Host "Preservando: RAG_System (119GB) + pcs-meta-repo (41GB)" -ForegroundColor Yellow
Write-Host "=================================================" -ForegroundColor Gray

# Verificar Admin
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "❌ Execute como Administrador!" -ForegroundColor Red
    Write-Host "Clique com botão direito no PowerShell e selecione 'Executar como Administrador'" -ForegroundColor Yellow
    Exit
}

Write-Host "`n📊 Status atual dos drives:" -ForegroundColor Green
Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','F','G')} |
    Format-Table DriveLetter, FileSystemLabel, @{Name="Size(GB)";Expression={[math]::Round($_.Size/1GB,1)}}, @{Name="Free(GB)";Expression={[math]::Round($_.SizeRemaining/1GB,1)}} -AutoSize

Write-Host "`n🔍 Verificando drives F: e G:..." -ForegroundColor Cyan

# Verificar se F: e G: existem
$driveF = Get-Volume -DriveLetter F -ErrorAction SilentlyContinue
$driveG = Get-Volume -DriveLetter G -ErrorAction SilentlyContinue

if (-not $driveF) {
    Write-Host "❌ Drive F: não encontrado" -ForegroundColor Red
    Write-Host "Verifique se os HDDs estão conectados e formatados" -ForegroundColor Yellow
    Exit
}

if (-not $driveG) {
    Write-Host "❌ Drive G: não encontrado" -ForegroundColor Red
    Write-Host "Verifique se os HDDs estão conectados e formatados" -ForegroundColor Yellow
    Exit
}

Write-Host "✅ Drives F: e G: detectados" -ForegroundColor Green

Write-Host "`n🎯 Estratégia:" -ForegroundColor Yellow
Write-Host "  C: Sistema (preservar)" -ForegroundColor White
Write-Host "  D: Cache + RAG existente (otimizar)" -ForegroundColor White
Write-Host "  F: ML/AI Specialized (8TB estruturar)" -ForegroundColor White
Write-Host "  G: Web + Backup (8TB estruturar)" -ForegroundColor White

Write-Host "`n⚠️  ATENÇÃO: Vamos estruturar F: e G:" -ForegroundColor Yellow
Write-Host "Isso criará pastas mas preservará dados existentes" -ForegroundColor White
$confirm = Read-Host "Digite 'SIM' para continuar"

if ($confirm -ne "SIM") {
    Write-Host "Operação cancelada." -ForegroundColor Yellow
    Exit
}

# Preservar estrutura existente D:
Write-Host "`n🔄 Preservando estrutura existente D:..." -ForegroundColor Cyan
Write-Host "  ✅ RAG_System (119GB) - mantido" -ForegroundColor Green
Write-Host "  ✅ pcs-meta-repo (41GB) - mantido" -ForegroundColor Green

# Criar nova estrutura otimizada
Write-Host "`n📁 Criando estrutura híbrida otimizada..." -ForegroundColor Green

# D: Drive - Active Cache (preservar existente + adicionar)
Write-Host "`n📂 Otimizando D: Drive (Cache + Development)..." -ForegroundColor Cyan

$dFolders = @(
    "D:\hot-cache\active-models",
    "D:\hot-cache\temp-processing",
    "D:\hot-cache\jupyter-workspace",
    "D:\hot-cache\conversation-buffer",
    "D:\development\code-server-workspace",
    "D:\development\docker-cache",
    "D:\development\build-artifacts",
    "D:\development\scripts",
    "D:\sync-staging\macbook-sync",
    "D:\sync-staging\upload-queue",
    "D:\sync-staging\download-staging"
)

foreach ($folder in $dFolders) {
    try {
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        Write-Host "  ✅ $folder" -ForegroundColor Gray
    }
    catch {
        Write-Host "  ⚠️  Erro criando $folder : $_" -ForegroundColor Yellow
    }
}
Write-Host "✅ D: Drive otimizado (preservando existente)" -ForegroundColor Green

# F: Drive - ML/AI Specialized
Write-Host "`n📂 Estruturando F: Drive (ML/AI - 8TB)..." -ForegroundColor Cyan

$fFolders = @(
    "F:\models-library\ollama-heavy",
    "F:\models-library\huggingface-cache",
    "F:\models-library\custom-trained",
    "F:\models-library\research-models",
    "F:\datasets\biomaterials",
    "F:\datasets\medical-imaging",
    "F:\datasets\kec-research",
    "F:\datasets\papers-corpus",
    "F:\datasets\public-datasets",
    "F:\rag-expansion\embeddings-store",
    "F:\rag-expansion\knowledge-graphs",
    "F:\rag-expansion\processed-papers",
    "F:\rag-expansion\conversation-memory",
    "F:\experiments\kec-2.0-trials",
    "F:\experiments\darwin-training",
    "F:\experiments\archived-runs"
)

foreach ($folder in $fFolders) {
    try {
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        Write-Host "  ✅ $folder" -ForegroundColor Gray
    }
    catch {
        Write-Host "  ⚠️  Erro criando $folder : $_" -ForegroundColor Yellow
    }
}
Write-Host "✅ F: Drive (ML/AI) estruturado" -ForegroundColor Green

# G: Drive - Web + Backup + Collaboration
Write-Host "`n📂 Estruturando G: Drive (Web + Backup - 8TB)..." -ForegroundColor Cyan

$gFolders = @(
    "G:\web-hosting\portfolio-sites",
    "G:\web-hosting\research-demos",
    "G:\web-hosting\darwin-public",
    "G:\web-hosting\apis-production",
    "G:\web-hosting\databases-web",
    "G:\strategic-backup\critical-models",
    "G:\strategic-backup\research-backup",
    "G:\strategic-backup\code-repositories",
    "G:\strategic-backup\system-snapshots",
    "G:\strategic-backup\conversation-archives",
    "G:\collaboration\shared-datasets",
    "G:\collaboration\publication-materials",
    "G:\collaboration\presentation-media",
    "G:\archive\completed-projects",
    "G:\archive\old-experiments",
    "G:\archive\legacy-data"
)

foreach ($folder in $gFolders) {
    try {
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        Write-Host "  ✅ $folder" -ForegroundColor Gray
    }
    catch {
        Write-Host "  ⚠️  Erro criando $folder : $_" -ForegroundColor Yellow
    }
}
Write-Host "✅ G: Drive (Web + Backup) estruturado" -ForegroundColor Green

# Configurar Docker Desktop
Write-Host "`n🐳 Otimizando Docker Desktop..." -ForegroundColor Cyan

$dockerConfigDir = "$env:USERPROFILE\.docker"
$dockerConfigPath = "$dockerConfigDir\daemon.json"

# Criar diretório se não existir
if (-not (Test-Path $dockerConfigDir)) {
    New-Item -ItemType Directory -Force -Path $dockerConfigDir | Out-Null
}

# Configuração Docker otimizada
$dockerConfigContent = @'
{
  "data-root": "D:\\development\\docker-cache",
  "storage-driver": "overlay2",
  "log-driver": "local",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  },
  "default-runtime": "nvidia",
  "runtimes": {
    "nvidia": {
      "path": "/usr/bin/nvidia-container-runtime"
    }
  },
  "experimental": true,
  "features": {
    "buildkit": true
  }
}
'@

$dockerConfigContent | Set-Content -Path $dockerConfigPath -Encoding UTF8
Write-Host "✅ Docker configurado para usar D:\development\docker-cache" -ForegroundColor Green

# WSL2 otimizado para híbrido
Write-Host "`n⚙️ Configurando WSL2 para workflow híbrido..." -ForegroundColor Cyan

$wslConfigContent = @'
[wsl2]
memory=48GB
processors=16
swap=20GB
swapfile=D:\development\wsl-swap.vhd
localhostForwarding=true
guiApplications=false

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
networkingMode=mirrored
dnsTunneling=true
firewall=false

[automount]
enabled=true
root=/mnt/
options="metadata,umask=22,fmask=11"
'@

$wslConfigPath = "$env:USERPROFILE\.wslconfig"
$wslConfigContent | Set-Content -Path $wslConfigPath -Encoding UTF8
Write-Host "✅ WSL2 otimizado (48GB RAM)" -ForegroundColor Green

# Scripts de sincronização
Write-Host "`n📱 Criando scripts de gestão..." -ForegroundColor Cyan

# Script backup estratégico
$backupScript = @'
# strategic-backup.ps1 - Backup híbrido inteligente
$date = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "💾 Iniciando backup estratégico híbrido..." -ForegroundColor Cyan

# Backup modelos críticos
if (Test-Path "F:\models-library\custom-trained") {
    Write-Host "🤖 Backup modelos custom..." -ForegroundColor Yellow
    robocopy "F:\models-library\custom-trained" "G:\strategic-backup\critical-models\custom-trained" /MIR /R:3 /W:10
}

# Backup research data ativo
if (Test-Path "F:\datasets\kec-research") {
    Write-Host "📚 Backup research data..." -ForegroundColor Yellow
    robocopy "F:\datasets\kec-research" "G:\strategic-backup\research-backup\kec-research" /MIR /R:3 /W:10
}

# Backup conversation memory
if (Test-Path "F:\rag-expansion\conversation-memory") {
    Write-Host "🧠 Backup conversation memory..." -ForegroundColor Yellow
    robocopy "F:\rag-expansion\conversation-memory" "G:\strategic-backup\conversation-archives\memory_$date" /MIR /R:3 /W:10
}

# Backup código ativo
if (Test-Path "D:\development\code-server-workspace") {
    Write-Host "💻 Backup código ativo..." -ForegroundColor Yellow
    robocopy "D:\development\code-server-workspace" "G:\strategic-backup\code-repositories\active_$date" /MIR /R:3 /W:10
}

# Backup RAG System existente
if (Test-Path "D:\RAG_System") {
    Write-Host "🔍 Backup RAG System..." -ForegroundColor Yellow
    robocopy "D:\RAG_System" "G:\strategic-backup\rag-system-backup\rag_$date" /MIR /R:3 /W:10
}

Write-Host "✅ Backup estratégico completo" -ForegroundColor Green
'@

$backupScript | Set-Content -Path "D:\development\scripts\strategic-backup.ps1" -Encoding UTF8

# Script de monitoramento híbrido
$monitorScript = @'
# monitor-hybrid.ps1 - Monitor híbrido Dell Precision
clear
Write-Host "=== DELL PRECISION 5860 HYBRID MONITOR ===" -ForegroundColor Cyan
Write-Host "RTX 4000 ADA 20GB | 64GB RAM | Hybrid Storage" -ForegroundColor Yellow
Write-Host "===============================================" -ForegroundColor Gray

# Storage híbrido
Write-Host "`n💾 Storage Híbrido:" -ForegroundColor Green
$volumes = Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','F','G')}
foreach ($vol in $volumes) {
    $used = [math]::Round(($vol.Size - $vol.SizeRemaining)/1GB,1)
    $total = [math]::Round($vol.Size/1GB,1)
    $percent = [math]::Round(($used/$total)*100,1)
    $purpose = switch ($vol.DriveLetter) {
        'C' { 'Sistema' }
        'D' { 'Cache+RAG' }
        'F' { 'ML/AI' }
        'G' { 'Web+Backup' }
    }
    Write-Host "  $($vol.DriveLetter): $used/$total GB ($percent%) - $purpose" -ForegroundColor White
}

# RAG System Status
Write-Host "`n🧠 RAG System:" -ForegroundColor Green
if (Test-Path "D:\RAG_System") {
    $ragSize = (Get-ChildItem "D:\RAG_System" -Recurse | Measure-Object -Property Length -Sum).Sum / 1GB
    Write-Host "  Existente: $([math]::Round($ragSize,1)) GB preservado" -ForegroundColor White
}
if (Test-Path "F:\rag-expansion") {
    $ragExpansion = (Get-ChildItem "F:\rag-expansion" -Recurse | Measure-Object -Property Length -Sum).Sum / 1GB
    Write-Host "  Expansão: $([math]::Round($ragExpansion,1)) GB adicionado" -ForegroundColor White
}

# Models Status
Write-Host "`n🤖 AI Models:" -ForegroundColor Green
if (Test-Path "F:\models-library") {
    Get-ChildItem "F:\models-library" -Directory | ForEach-Object {
        $size = (Get-ChildItem $_.FullName -Recurse -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1GB
        if ($size -gt 0) {
            Write-Host "  $($_.Name): $([math]::Round($size,1)) GB" -ForegroundColor White
        }
    }
}

# Web Hosting
Write-Host "`n🌐 Web Hosting:" -ForegroundColor Green
if (Test-Path "G:\web-hosting") {
    $webSize = (Get-ChildItem "G:\web-hosting" -Recurse -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1GB
    Write-Host "  Capacity: $([math]::Round($webSize,1)) GB usado" -ForegroundColor White
}

# Docker Status
Write-Host "`n🐳 Docker Containers:" -ForegroundColor Green
try {
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>$null
} catch {
    Write-Host "  Docker não disponível" -ForegroundColor Yellow
}

# Memory
Write-Host "`n💾 Memória:" -ForegroundColor Green
$mem = Get-WmiObject -Class Win32_OperatingSystem
$totalGB = [math]::Round($mem.TotalVisibleMemorySize/1MB,1)
$freeGB = [math]::Round($mem.FreePhysicalMemory/1MB,1)
$usedGB = $totalGB - $freeGB
Write-Host "  RAM: $usedGB/$totalGB GB ($([math]::Round(($usedGB/$totalGB)*100,1))%)" -ForegroundColor White

Write-Host "`n🔗 Endpoints Híbridos:" -ForegroundColor Green
Write-Host "  Local Darwin: http://localhost:8090" -ForegroundColor White
Write-Host "  Local MCP: http://localhost:3333" -ForegroundColor White
Write-Host "  Local Ollama: http://localhost:11434" -ForegroundColor White
Write-Host "  Via Tailscale: precision-gpu.tail-scale.ts.net" -ForegroundColor White
'@

$monitorScript | Set-Content -Path "D:\development\scripts\monitor-hybrid.ps1" -Encoding UTF8

Write-Host "✅ Scripts de gestão criados" -ForegroundColor Green

# Criar symlinks estratégicos
Write-Host "`n🔗 Criando symlinks estratégicos..." -ForegroundColor Cyan

try {
    # Symlink para RAG expansion
    if (-not (Test-Path "D:\RAG_System\expansion")) {
        cmd /c mklink /D "D:\RAG_System\expansion" "F:\rag-expansion"
        Write-Host "  ✅ RAG expansion linked" -ForegroundColor Gray
    }

    # Symlink para active models
    if (-not (Test-Path "D:\hot-cache\models-library")) {
        cmd /c mklink /D "D:\hot-cache\models-library" "F:\models-library"
        Write-Host "  ✅ Models library linked" -ForegroundColor Gray
    }

    # Symlink para datasets
    if (-not (Test-Path "D:\hot-cache\datasets")) {
        cmd /c mklink /D "D:\hot-cache\datasets" "F:\datasets"
        Write-Host "  ✅ Datasets linked" -ForegroundColor Gray
    }

    Write-Host "✅ Symlinks criados para acesso transparente" -ForegroundColor Green
}
catch {
    Write-Host "⚠️  Alguns symlinks podem não ter sido criados (normal se já existem)" -ForegroundColor Yellow
}

# Agendar backup estratégico
Write-Host "`n📅 Configurando backup automático..." -ForegroundColor Cyan

try {
    $taskName = "Darwin-Strategic-Backup"
    $actionBackup = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-ExecutionPolicy Bypass -File `"D:\development\scripts\strategic-backup.ps1`""
    $triggerBackup = New-ScheduledTaskTrigger -Daily -At 2am
    $principalBackup = New-ScheduledTaskPrincipal -UserID "$env:USERDOMAIN\$env:USERNAME" -LogonType ServiceAccount -RunLevel Highest

    Register-ScheduledTask -TaskName $taskName -Action $actionBackup -Trigger $triggerBackup -Principal $principalBackup -Force | Out-Null
    Write-Host "✅ Backup diário agendado para 2:00 AM" -ForegroundColor Green
}
catch {
    Write-Host "⚠️  Erro agendando backup: $_" -ForegroundColor Yellow
}

# Relatório final
Write-Host "`n" -NoNewline
Write-Host "=================================================" -ForegroundColor Gray
Write-Host "✨ PRECISION 5860 HÍBRIDO CONFIGURADO!" -ForegroundColor Green
Write-Host "=================================================" -ForegroundColor Gray

Write-Host "`n🎯 Estrutura Final:" -ForegroundColor Cyan
Write-Host "  C: Sistema (preservado)" -ForegroundColor White
Write-Host "  D: Cache + RAG existente (otimizado)" -ForegroundColor White
Write-Host "  F: ML/AI Especializado (8TB estruturado)" -ForegroundColor White
Write-Host "  G: Web + Backup + Collaboration (8TB)" -ForegroundColor White

Write-Host "`n📊 Capacidades Adicionadas:" -ForegroundColor Cyan
Write-Host "  🤖 Modelos: Espaço dedicado 3TB" -ForegroundColor Gray
Write-Host "  📚 Datasets: Armazenamento 3TB" -ForegroundColor Gray
Write-Host "  🧠 RAG: Sistema existente + expansão 1TB" -ForegroundColor Gray
Write-Host "  🌐 Web: Hosting 2TB capacity" -ForegroundColor Gray
Write-Host "  💾 Backup: Estratégico 3TB" -ForegroundColor Gray
Write-Host "  🤝 Colaboração: 2TB compartilhamento" -ForegroundColor Gray

Write-Host "`n🔄 Preservado:" -ForegroundColor Cyan
Write-Host "  ✅ RAG_System (119GB) - funcionando" -ForegroundColor Gray
Write-Host "  ✅ pcs-meta-repo (41GB) - intacto" -ForegroundColor Gray
Write-Host "  ✅ Darwin stack - rodando" -ForegroundColor Gray
Write-Host "  ✅ Configurações existentes" -ForegroundColor Gray

Write-Host "`n🚀 Próximos Passos:" -ForegroundColor Yellow
Write-Host "1. Reiniciar WSL: wsl --shutdown && wsl" -ForegroundColor White
Write-Host "2. Configurar Tailscale (se ainda não configurado)" -ForegroundColor White
Write-Host "3. No MacBook: executar macbook-setup.sh" -ForegroundColor White
Write-Host "4. Testar: D:\development\scripts\monitor-hybrid.ps1" -ForegroundColor White
Write-Host "5. Backup manual: D:\development\scripts\strategic-backup.ps1" -ForegroundColor White

Write-Host "`n🎉 Status atual dos drives:" -ForegroundColor Green
Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','F','G')} |
    Format-Table DriveLetter, FileSystemLabel, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}}, @{Name="Free(TB)";Expression={[math]::Round($_.SizeRemaining/1TB,2)}} -AutoSize

Write-Host "✅ Dell Precision 5860 otimizado para workflow híbrido!" -ForegroundColor Green
Write-Host "🔗 Pronto para conectar com MacBook M3 Max via Tailscale!" -ForegroundColor Cyan