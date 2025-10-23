# PowerShell Script - Setup Storage Windows
# Execute como Administrador no PowerShell
# Dell Precision 5860 - Storage Setup

Write-Host "🖥️ Dell Precision 5860 - Storage Configuration" -ForegroundColor Cyan
Write-Host "RTX 4000 ADA 20GB | 64GB RAM | SSDs + HDDs" -ForegroundColor Yellow
Write-Host "==========================================" -ForegroundColor Gray

# Verificar se está executando como Admin
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator"))
{
    Write-Host "❌ Execute este script como Administrador!" -ForegroundColor Red
    Write-Host "Clique com botão direito no PowerShell e selecione 'Executar como Administrador'" -ForegroundColor Yellow
    Exit
}

Write-Host "`n📊 Detectando discos..." -ForegroundColor Green

# Listar discos atuais
Get-Disk | Format-Table Number, FriendlyName, Size, PartitionStyle, OperationalStatus -AutoSize

Write-Host "`n⚠️  ATENÇÃO: Vamos formatar os HDDs de 8TB" -ForegroundColor Yellow
Write-Host "Isso apagará TODOS os dados nesses discos!" -ForegroundColor Red
$confirm = Read-Host "Digite 'SIM' para continuar"

if ($confirm -ne "SIM") {
    Write-Host "Operação cancelada." -ForegroundColor Yellow
    Exit
}

# Função para formatar disco
function Format-DataDisk {
    param(
        [int]$DiskNumber,
        [string]$DriveLetter,
        [string]$Label
    )

    Write-Host "`n💾 Formatando Disco $DiskNumber como $DriveLetter : $Label" -ForegroundColor Cyan

    try {
        # Limpar disco
        Clear-Disk -Number $DiskNumber -RemoveData -RemoveOEM -Confirm:$false -ErrorAction SilentlyContinue

        # Inicializar como GPT
        Initialize-Disk -Number $DiskNumber -PartitionStyle GPT -ErrorAction Stop

        # Criar partição
        $partition = New-Partition -DiskNumber $DiskNumber -UseMaximumSize -DriveLetter $DriveLetter

        # Formatar como NTFS
        Format-Volume -DriveLetter $DriveLetter -FileSystem NTFS -NewFileSystemLabel $Label -Confirm:$false -Force

        Write-Host "✅ Disco $DriveLetter formatado com sucesso!" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "❌ Erro ao formatar disco $DiskNumber : $_" -ForegroundColor Red
        return $false
    }
}

# Identificar HDDs de 8TB
$hdds = Get-Disk | Where-Object {$_.Size -gt 7TB -and $_.Size -lt 9TB}

if ($hdds.Count -lt 2) {
    Write-Host "❌ Não foram encontrados 2 HDDs de 8TB" -ForegroundColor Red
    Write-Host "Discos encontrados:" -ForegroundColor Yellow
    Get-Disk | Format-Table Number, FriendlyName, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}} -AutoSize
    Exit
}

# Formatar primeiro HDD como E:
$disk1 = $hdds[0].Number
if (Format-DataDisk -DiskNumber $disk1 -DriveLetter "E" -Label "ML-Data") {
    Write-Host "✅ Drive E: (ML-Data) pronto!" -ForegroundColor Green
}

# Formatar segundo HDD como F:
$disk2 = $hdds[1].Number
if (Format-DataDisk -DiskNumber $disk2 -DriveLetter "F" -Label "Backup") {
    Write-Host "✅ Drive F: (Backup) pronto!" -ForegroundColor Green
}

Write-Host "`n📁 Criando estrutura de pastas..." -ForegroundColor Cyan

# Criar estrutura no SSD D:
$dFolders = @(
    "D:\models\ollama",
    "D:\models\huggingface",
    "D:\models\custom\darwin",
    "D:\cache\docker-volumes",
    "D:\cache\redis",
    "D:\cache\chromadb",
    "D:\cache\postgres",
    "D:\active-datasets\kec-2.0\biomaterials",
    "D:\active-datasets\kec-2.0\experiments",
    "D:\jupyter-workspaces\mestrado"
)

foreach ($folder in $dFolders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}
Write-Host "✅ Estrutura SSD D: criada" -ForegroundColor Green

# Criar estrutura no HDD E:
$eFolders = @(
    "E:\datasets\biomaterials",
    "E:\datasets\medical-imaging",
    "E:\datasets\molecular-data",
    "E:\datasets\archived-experiments",
    "E:\backups\models",
    "E:\backups\code",
    "E:\backups\databases",
    "E:\raw-data"
)

foreach ($folder in $eFolders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}
Write-Host "✅ Estrutura HDD E: criada" -ForegroundColor Green

# Criar estrutura no HDD F:
$fFolders = @(
    "F:\mirror\datasets",
    "F:\mirror\backups",
    "F:\archive\completed-projects",
    "F:\archive\publications",
    "F:\archive\versions",
    "F:\media"
)

foreach ($folder in $fFolders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}
Write-Host "✅ Estrutura HDD F: criada" -ForegroundColor Green

# Configurar Docker Desktop
Write-Host "`n🐳 Configurando Docker Desktop..." -ForegroundColor Cyan

$dockerConfig = @{
    "data-root" = "D:\\cache\\docker"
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
    "debug" = $false
    "experimental" = $true
}

$dockerConfigPath = "$env:USERPROFILE\.docker\daemon.json"
$dockerConfig | ConvertTo-Json -Depth 3 | Set-Content -Path $dockerConfigPath
Write-Host "✅ Docker configurado para usar D:\cache\docker" -ForegroundColor Green

# Criar arquivo .wslconfig
Write-Host "`n⚙️ Configurando WSL2..." -ForegroundColor Cyan

$wslConfig = @"
[wsl2]
memory=48GB
processors=16
swap=16GB
swapfile=D:\\wslswap.vhd
localhostForwarding=true
guiApplications=false

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
"@

$wslConfigPath = "$env:USERPROFILE\.wslconfig"
$wslConfig | Set-Content -Path $wslConfigPath
Write-Host "✅ WSL2 configurado para alta performance" -ForegroundColor Green

# Criar task de backup no Task Scheduler
Write-Host "`n📅 Configurando backup automatizado..." -ForegroundColor Cyan

$taskName = "Darwin-Backup"
$taskPath = "C:\Users\$env:USERNAME\workspace\kec-biomaterials-scaffolds\backup-darwin.ps1"

# Script de backup PowerShell
$backupScript = @'
# Darwin Backup Script
$date = Get-Date -Format "yyyyMMdd_HHmmss"
$logFile = "E:\backups\backup_$date.log"

Write-Output "Starting backup at $(Get-Date)" | Out-File $logFile

# Backup models
robocopy D:\models E:\backups\models /MIR /LOG+:$logFile

# Backup cache
robocopy D:\cache\redis E:\backups\redis /MIR /LOG+:$logFile

# Mirror to F:
robocopy E:\datasets\biomaterials F:\mirror\datasets\biomaterials /MIR /LOG+:$logFile
robocopy E:\backups F:\mirror\backups /MIR /LOG+:$logFile

Write-Output "Backup completed at $(Get-Date)" | Out-File $logFile -Append
'@

$backupScript | Set-Content -Path $taskPath

# Criar tarefa agendada
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-ExecutionPolicy Bypass -File `"$taskPath`""
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
$principal = New-ScheduledTaskPrincipal -UserID "$env:USERDOMAIN\$env:USERNAME" -LogonType ServiceAccount -RunLevel Highest

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Force | Out-Null
Write-Host "✅ Backup diário configurado para 3:00 AM" -ForegroundColor Green

# Relatório final
Write-Host "`n" -NoNewline
Write-Host "==========================================" -ForegroundColor Gray
Write-Host "✨ CONFIGURAÇÃO COMPLETA!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Gray

Write-Host "`n📊 Status dos Drives:" -ForegroundColor Cyan
Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','E','F')} |
    Format-Table DriveLetter, FileSystemLabel, @{Name="Size(GB)";Expression={[math]::Round($_.Size/1GB,2)}}, @{Name="Free(GB)";Expression={[math]::Round($_.SizeRemaining/1GB,2)}} -AutoSize

Write-Host "`n🚀 Próximos Passos:" -ForegroundColor Yellow
Write-Host "1. Reinicie o WSL: wsl --shutdown" -ForegroundColor White
Write-Host "2. Reinicie o Docker Desktop" -ForegroundColor White
Write-Host "3. No WSL, execute: ./migrate-storage.sh" -ForegroundColor White
Write-Host "4. Teste GPU: nvidia-smi" -ForegroundColor White
Write-Host "5. Monitore: ./monitor-darwin.sh" -ForegroundColor White

Write-Host "`n💡 Dicas de Performance:" -ForegroundColor Cyan
Write-Host "- RTX 4000 ADA configurada para 80% VRAM com JAX" -ForegroundColor Gray
Write-Host "- 48GB RAM alocados para WSL2 (75% do total)" -ForegroundColor Gray
Write-Host "- Swap de 16GB no SSD D: para overflow" -ForegroundColor Gray
Write-Host "- Docker usando cache no SSD D:" -ForegroundColor Gray

Write-Host "`n✅ Sua workstation está otimizada para ML/AI!" -ForegroundColor Green