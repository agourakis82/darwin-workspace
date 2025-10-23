# Script para verificar e configurar drives
Write-Host "=== VERIFICANDO SITUACAO DOS DRIVES ===" -ForegroundColor Cyan

# Verificar todos os discos
Write-Host "`n1. Todos os discos fisicos:" -ForegroundColor Yellow
Get-Disk | Format-Table Number, FriendlyName, @{Name="Size(TB)";Expression={[math]::Round($_.Size/1TB,2)}}, PartitionStyle, OperationalStatus -AutoSize

# Verificar volumes atuais
Write-Host "`n2. Volumes atuais:" -ForegroundColor Yellow
Get-Volume | Format-Table DriveLetter, FileSystemLabel, @{Name="Size(GB)";Expression={[math]::Round($_.Size/1GB,1)}}, @{Name="Free(GB)";Expression={[math]::Round($_.SizeRemaining/1GB,1)}} -AutoSize

# Verificar discos nao inicializados
Write-Host "`n3. Discos nao inicializados:" -ForegroundColor Yellow
Get-Disk | Where-Object {$_.PartitionStyle -eq 'RAW'}

# Verificar particoes sem letra
Write-Host "`n4. Particoes sem letra de drive:" -ForegroundColor Yellow
Get-Partition | Where-Object {$_.DriveLetter -eq $null -and $_.Size -gt 1GB} | Format-Table DiskNumber, PartitionNumber, @{Name="Size(GB)";Expression={[math]::Round($_.Size/1GB,1)}}

Write-Host "`n=== PROXIMO PASSO ===" -ForegroundColor Green
Write-Host "Se existem discos de ~8TB nao configurados, execute o proximo script" -ForegroundColor White