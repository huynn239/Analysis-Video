# Script để compact Docker VHDX file
$vhdxPath = "$env:USERPROFILE\AppData\Local\Docker\wsl\data\docker_data.vhdx"

Write-Host "Shutting down WSL..." -ForegroundColor Yellow
wsl --shutdown

Write-Host "Compacting VHDX file: $vhdxPath" -ForegroundColor Yellow
Write-Host "This may take several minutes..." -ForegroundColor Cyan

# Compact VHDX
Optimize-VHD -Path $vhdxPath -Mode Full

Write-Host "Done! VHDX file has been compacted." -ForegroundColor Green
