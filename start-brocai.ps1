# Start BrocAi Backend (Django) & Frontend (Ionic Angular)
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Starting BrocAi Django Backend on http://127.0.0.1:8000 ..." -ForegroundColor Magenta
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; python manage.py runserver 127.0.0.1:8000"

Write-Host "Starting BrocAi Ionic Frontend on http://localhost:4200 ..." -ForegroundColor Cyan
Set-Location "$root\frontend"
npm start
