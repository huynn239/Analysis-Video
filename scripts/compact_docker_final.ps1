# Cách tốt nhất: Export và Import lại Docker WSL
Write-Host "=== COMPACT DOCKER WSL ===" -ForegroundColor Cyan
Write-Host ""

# 1. Shutdown
Write-Host "[1/5] Shutting down Docker..." -ForegroundColor Yellow
wsl --shutdown
Start-Sleep -Seconds 5

# 2. Check size before
$vhdxPath = "$env:USERPROFILE\AppData\Local\Docker\wsl\disk\docker_data.vhdx"
$sizeBefore = (Get-Item $vhdxPath).Length / 1GB
Write-Host "[2/5] Current size: $([math]::Round($sizeBefore, 2)) GB" -ForegroundColor Yellow

# 3. Export
Write-Host "[3/5] Exporting docker-desktop-data..." -ForegroundColor Yellow
Write-Host "      This may take 5-10 minutes..." -ForegroundColor Gray
wsl --export docker-desktop-data "$env:TEMP\docker-desktop-data.tar"

# 4. Unregister
Write-Host "[4/5] Unregistering old distribution..." -ForegroundColor Yellow
wsl --unregister docker-desktop-data

# 5. Import
Write-Host "[5/5] Importing back..." -ForegroundColor Yellow
Write-Host "      This may take 5-10 minutes..." -ForegroundColor Gray
wsl --import docker-desktop-data "$env:USERPROFILE\AppData\Local\Docker\wsl\data" "$env:TEMP\docker-desktop-data.tar" --version 2

# Cleanup
Remove-Item "$env:TEMP\docker-desktop-data.tar" -Force

# Check size after
$sizeAfter = (Get-Item $vhdxPath).Length / 1GB
$saved = $sizeBefore - $sizeAfter

Write-Host ""
Write-Host "=== DONE ===" -ForegroundColor Green
Write-Host "Before: $([math]::Round($sizeBefore, 2)) GB" -ForegroundColor White
Write-Host "After:  $([math]::Round($sizeAfter, 2)) GB" -ForegroundColor White
Write-Host "Saved:  $([math]::Round($saved, 2)) GB" -ForegroundColor Green
Write-Host ""
Write-Host "Please restart Docker Desktop!" -ForegroundColor Yellow
