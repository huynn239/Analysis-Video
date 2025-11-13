# Compact Docker VHDX bằng diskpart
Write-Host "Shutting down WSL and Docker..." -ForegroundColor Yellow
wsl --shutdown
Start-Sleep -Seconds 3

Write-Host "Compacting VHDX file..." -ForegroundColor Yellow
Write-Host "This may take 5-10 minutes..." -ForegroundColor Cyan

diskpart /s "D:\THWork\compact_docker_diskpart.txt"

Write-Host "`nDone! Check the file size:" -ForegroundColor Green
Get-Item "$env:USERPROFILE\AppData\Local\Docker\wsl\disk\docker_data.vhdx" | Select-Object Name, @{Name="Size(GB)";Expression={[math]::Round($_.Length/1GB, 2)}}
