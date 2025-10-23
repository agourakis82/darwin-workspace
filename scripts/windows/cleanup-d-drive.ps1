# 🧹 Script de Limpeza D: Drive
# Libera ~506GB removendo arquivos desnecessários da migração WSL

Write-Host "🚀 LIMPEZA D: DRIVE - Liberando ~506GB" -ForegroundColor Cyan
Write-Host "=" * 60

# Verificar espaço antes
Write-Host "`n📊 Espaço em D: ANTES da limpeza:" -ForegroundColor Yellow
$beforeSpace = Get-PSDrive D | Select-Object Used,Free
Write-Host "  Usado: $([math]::Round($beforeSpace.Used/1GB, 2)) GB"
Write-Host "  Livre: $([math]::Round($beforeSpace.Free/1GB, 2)) GB"

# Arquivos para remover
$filesToRemove = @(
    "D:\WSL-Ubuntu\Ubuntu-22.04.tar",
    "D:\Ubuntu2204.zip"
)

$dirsToRemove = @(
    "D:\staging_ws",
    "D:\development\workspace"
)

# Remover arquivos grandes
Write-Host "`n🗑️  Removendo arquivos grandes..." -ForegroundColor Yellow
foreach ($file in $filesToRemove) {
    if (Test-Path $file) {
        $size = (Get-Item $file).Length / 1GB
        Write-Host "  Removendo: $file ($([math]::Round($size, 2)) GB)" -ForegroundColor White
        try {
            Remove-Item $file -Force -ErrorAction Stop
            Write-Host "    ✅ Removido com sucesso!" -ForegroundColor Green
        } catch {
            Write-Host "    ❌ Erro: $_" -ForegroundColor Red
        }
    } else {
        Write-Host "  ⏭️  Arquivo não encontrado: $file" -ForegroundColor Gray
    }
}

# Remover diretórios antigos
Write-Host "`n🗑️  Removendo diretórios antigos..." -ForegroundColor Yellow
foreach ($dir in $dirsToRemove) {
    if (Test-Path $dir) {
        $size = (Get-ChildItem $dir -Recurse -Force | Measure-Object -Property Length -Sum).Sum / 1GB
        Write-Host "  Removendo: $dir ($([math]::Round($size, 2)) GB)" -ForegroundColor White

        $confirm = Read-Host "  Confirmar remoção de $dir? (s/N)"
        if ($confirm -eq 's' -or $confirm -eq 'S') {
            try {
                Remove-Item $dir -Recurse -Force -ErrorAction Stop
                Write-Host "    ✅ Removido com sucesso!" -ForegroundColor Green
            } catch {
                Write-Host "    ❌ Erro: $_" -ForegroundColor Red
            }
        } else {
            Write-Host "    ⏭️  Ignorado pelo usuário" -ForegroundColor Gray
        }
    } else {
        Write-Host "  ⏭️  Diretório não encontrado: $dir" -ForegroundColor Gray
    }
}

# Verificar espaço depois
Write-Host "`n📊 Espaço em D: DEPOIS da limpeza:" -ForegroundColor Yellow
$afterSpace = Get-PSDrive D | Select-Object Used,Free
Write-Host "  Usado: $([math]::Round($afterSpace.Used/1GB, 2)) GB"
Write-Host "  Livre: $([math]::Round($afterSpace.Free/1GB, 2)) GB"

$liberated = ($afterSpace.Free - $beforeSpace.Free) / 1GB
Write-Host "`n🎉 Espaço liberado: $([math]::Round($liberated, 2)) GB" -ForegroundColor Green

Write-Host "`n✅ Limpeza concluída!" -ForegroundColor Green
Write-Host "`nPressione qualquer tecla para fechar..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")