# Script PowerShell para migrar WSL completo para D:
# Execute este script como Administrador no Windows

param(
    [Parameter(Mandatory=$false)]
    [string]$DistroName = "Ubuntu",

    [Parameter(Mandatory=$false)]
    [string]$TargetPath = "D:\WSL-Ubuntu"
)

Write-Host "=== Migração WSL para D: ===" -ForegroundColor Green
Write-Host ""

# 1. Verificar espaço disponível
Write-Host "1. Verificando espaços disponíveis..." -ForegroundColor Yellow
$cDrive = Get-WmiObject -Class Win32_LogicalDisk | Where-Object {$_.DeviceID -eq "C:"}
$dDrive = Get-WmiObject -Class Win32_LogicalDisk | Where-Object {$_.DeviceID -eq "D:"}

$cFreeGB = [math]::Round($cDrive.FreeSpace / 1GB, 2)
$dFreeGB = [math]::Round($dDrive.FreeSpace / 1GB, 2)

Write-Host "C: disponível: $cFreeGB GB" -ForegroundColor Cyan
Write-Host "D: disponível: $dFreeGB GB" -ForegroundColor Cyan
Write-Host ""

# 2. Verificar distribuição WSL
Write-Host "2. Verificando distribuições WSL..." -ForegroundColor Yellow
$wslList = wsl --list --verbose
Write-Host $wslList
Write-Host ""

# 3. Criar diretório de destino
Write-Host "3. Criando diretório de destino..." -ForegroundColor Yellow
if (!(Test-Path $TargetPath)) {
    New-Item -ItemType Directory -Path $TargetPath -Force
    Write-Host "Criado: $TargetPath" -ForegroundColor Green
}

# 4. Parar WSL
Write-Host "4. Parando WSL..." -ForegroundColor Yellow
wsl --shutdown
Start-Sleep -Seconds 5
Write-Host "WSL parado." -ForegroundColor Green
Write-Host ""

# 5. Exportar distribuição
Write-Host "5. Exportando distribuição $DistroName..." -ForegroundColor Yellow
$exportPath = "$TargetPath\$DistroName.tar"
Write-Host "Exportando para: $exportPath" -ForegroundColor Cyan
wsl --export $DistroName $exportPath

if (Test-Path $exportPath) {
    $exportSizeGB = [math]::Round((Get-Item $exportPath).Length / 1GB, 2)
    Write-Host "Exportação concluída: $exportSizeGB GB" -ForegroundColor Green
} else {
    Write-Host "ERRO: Falha na exportação!" -ForegroundColor Red
    exit 1
}
Write-Host ""

# 6. Desregistrar distribuição original
Write-Host "6. Desregistrando distribuição original..." -ForegroundColor Yellow
$confirm = Read-Host "Confirma remoção da distribuição original no C:? (s/N)"
if ($confirm -eq "s" -or $confirm -eq "S") {
    wsl --unregister $DistroName
    Write-Host "Distribuição original removida." -ForegroundColor Green
} else {
    Write-Host "Distribuição original mantida (você pode remover depois)." -ForegroundColor Yellow
}
Write-Host ""

# 7. Importar no novo local
Write-Host "7. Importando no novo local..." -ForegroundColor Yellow
$importPath = "$TargetPath\$DistroName"
Write-Host "Importando para: $importPath" -ForegroundColor Cyan
wsl --import $DistroName $importPath $exportPath

# 8. Configurar como padrão
Write-Host "8. Configurando como distribuição padrão..." -ForegroundColor Yellow
wsl --set-default $DistroName

# 9. Testar novo WSL
Write-Host "9. Testando novo WSL..." -ForegroundColor Yellow
$testResult = wsl -d $DistroName -- pwd
if ($testResult -eq "/root" -or $testResult.Contains("/")) {
    Write-Host "WSL funcionando corretamente em D:!" -ForegroundColor Green
} else {
    Write-Host "ERRO: WSL não está funcionando!" -ForegroundColor Red
}

# 10. Verificar espaço liberado
Write-Host "10. Verificando espaços após migração..." -ForegroundColor Yellow
$cDriveAfter = Get-WmiObject -Class Win32_LogicalDisk | Where-Object {$_.DeviceID -eq "C:"}
$cFreeAfterGB = [math]::Round($cDriveAfter.FreeSpace / 1GB, 2)
$spaceSavedGB = $cFreeAfterGB - $cFreeGB

Write-Host "C: disponível agora: $cFreeAfterGB GB" -ForegroundColor Cyan
Write-Host "Espaço liberado: $spaceSavedGB GB" -ForegroundColor Green
Write-Host ""

# 11. Limpeza opcional
$cleanupExport = Read-Host "Remover arquivo de exportação temporário? (s/N)"
if ($cleanupExport -eq "s" -or $cleanupExport -eq "S") {
    Remove-Item $exportPath -Force
    Write-Host "Arquivo de exportação removido." -ForegroundColor Green
}

Write-Host ""
Write-Host "=== MIGRAÇÃO CONCLUÍDA! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Próximos passos:" -ForegroundColor Yellow
Write-Host "1. Abra novo terminal WSL"
Write-Host "2. Configure seu usuário: sudo adduser nomedousuario"
Write-Host "3. Configure sudoers: sudo usermod -aG sudo nomedousuario"
Write-Host "4. Configure usuário padrão: wsl --set-default-user nomedousuario"
Write-Host ""
Write-Host "Localização atual do WSL: $importPath" -ForegroundColor Cyan