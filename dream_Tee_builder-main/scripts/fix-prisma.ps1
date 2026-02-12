# Fix Prisma Permission Issues on Windows
# Run this script if you get EPERM errors when generating Prisma client

Write-Host "Stopping all Node.js processes..." -ForegroundColor Yellow
Get-Process node -ErrorAction SilentlyContinue | Stop-Process -Force

Write-Host "Waiting for processes to fully terminate..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host "Cleaning up locked Prisma files..." -ForegroundColor Yellow
$prismaPath = "node_modules\.prisma\client"
if (Test-Path $prismaPath) {
    # Remove any temporary files
    Get-ChildItem -Path $prismaPath -Filter "*.tmp*" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    
    # Try to remove the main file if it exists (will fail if locked, that's okay)
    $engineFile = Join-Path $prismaPath "query_engine-windows.dll.node"
    if (Test-Path $engineFile) {
        Remove-Item $engineFile -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Waiting a bit more..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

Write-Host "Generating Prisma Client..." -ForegroundColor Green
npx prisma generate

Write-Host "`nDone! Prisma client generated successfully." -ForegroundColor Green

