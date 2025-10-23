# Script para formatar HDDs de 8TB como F: e G:
Write-Host "=== FORMATANDO HDDs 8TB COMO F: E G: ===" -ForegroundColor Cyan

# Verificar Admin
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "ERRO: Execute como Administrador!" -ForegroundColor Red
    Exit
}

Write-Host "`nSituacao atual:" -ForegroundColor Yellow
Write-Host "- Disco 0: ST8000VE001 (7.28TB) - Online" -ForegroundColor White
Write-Host "- Disco 1: ST8000VE001 (7.28TB) - Online" -ForegroundColor White
Write-Host "- F:, G:, E: existem mas estao vazios (0 GB)" -ForegroundColor White

Write-Host "`nPlano:" -ForegroundColor Yellow
Write-Host "- Disco 0 -> F: (ML/AI - 8TB)" -ForegroundColor White
Write-Host "- Disco 1 -> G: (Web/Backup - 8TB)" -ForegroundColor White
Write-Host "- E: pode ser ignorado ou usado posteriormente" -ForegroundColor Gray

Write-Host "`nATENCAO: Isso formatara os discos 0 e 1 completamente!" -ForegroundColor Red
Write-Host "Todos os dados serao perdidos!" -ForegroundColor Red
$confirm = Read-Host "Digite 'FORMATAR' para continuar"

if ($confirm -ne "FORMATAR") {
    Write-Host "Operacao cancelada." -ForegroundColor Yellow
    Exit
}

# Funcao para formatar disco
function Format-DiskAsVolume {
    param(
        [int]$DiskNumber,
        [string]$DriveLetter,
        [string]$Label
    )

    Write-Host "`nFormatando Disco $DiskNumber como $DriveLetter : $Label" -ForegroundColor Cyan

    try {
        # Limpar disco completamente
        Write-Host "  Limpando disco $DiskNumber..." -ForegroundColor Yellow
        Clear-Disk -Number $DiskNumber -RemoveData -RemoveOEM -Confirm:$false -ErrorAction SilentlyContinue

        # Inicializar como GPT
        Write-Host "  Inicializando como GPT..." -ForegroundColor Yellow
        Initialize-Disk -Number $DiskNumber -PartitionStyle GPT -ErrorAction Stop

        # Criar particao usando todo o espaco
        Write-Host "  Criando particao..." -ForegroundColor Yellow
        $partition = New-Partition -DiskNumber $DiskNumber -UseMaximumSize -DriveLetter $DriveLetter

        # Formatar como NTFS com cluster otimizado
        Write-Host "  Formatando como NTFS..." -ForegroundColor Yellow
        Format-Volume -DriveLetter $DriveLetter -FileSystem NTFS -NewFileSystemLabel $Label -AllocationUnitSize 64KB -Confirm:$false -Force

        Write-Host "  OK: Disco $DiskNumber -> $DriveLetter : $Label formatado!" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "  ERRO: Falha ao formatar disco $DiskNumber : $_" -ForegroundColor Red
        return $false
    }
}

# Formatar Disco 0 como F: (ML/AI)
Write-Host "`n=== FORMATANDO DISCO 0 COMO F: ===" -ForegroundColor Cyan
$success1 = Format-DiskAsVolume -DiskNumber 0 -DriveLetter "F" -Label "ML-AI"

# Formatar Disco 1 como G: (Web/Backup)
Write-Host "`n=== FORMATANDO DISCO 1 COMO G: ===" -ForegroundColor Cyan
$success2 = Format-DiskAsVolume -DiskNumber 1 -DriveLetter "G" -Label "Web-Backup"

# Verificar resultado
Write-Host "`n=== RESULTADO ===" -ForegroundColor Green

if ($success1 -and $success2) {
    Write-Host "SUCESSO: Ambos os discos formatados!" -ForegroundColor Green

    # Mostrar status final
    Write-Host "`nStatus final dos drives:" -ForegroundColor Cyan
    Get-Volume | Where-Object {$_.DriveLetter -in @('C','D','F','G')} |
        Format-Table DriveLetter, FileSystemLabel, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}}, @{Name="Free(TB)";Expression={[math]::Round($_.SizeRemaining/1TB,2)}} -AutoSize

    Write-Host "Agora execute: .\precision-setup-clean.ps1" -ForegroundColor Yellow
    Write-Host "(O script anterior agora vai funcionar perfeitamente)" -ForegroundColor White
}
else {
    Write-Host "ERRO: Nem todos os discos foram formatados corretamente" -ForegroundColor Red
    Write-Host "Verifique os erros acima e tente novamente" -ForegroundColor Yellow
}

Write-Host "`n=== PROXIMOS PASSOS ===" -ForegroundColor Cyan
Write-Host "1. Se sucesso: .\precision-setup-clean.ps1" -ForegroundColor White
Write-Host "2. Se erro: verificar conexoes SATA e tentar novamente" -ForegroundColor White