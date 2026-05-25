Write-Host "=== AIventory-X Setup ==="

Set-Location "$PSScriptRoot\..\backend"
pip install -r requirements.txt
python seed_all.py

Set-Location "$PSScriptRoot\.."
Write-Host "Run migrations from project root:"
Write-Host "  alembic upgrade head"

Set-Location "$PSScriptRoot\..\frontend"
npm install

Write-Host ""
Write-Host "Setup done. Start in two terminals:"
Write-Host "  scripts\start-backend.ps1"
Write-Host "  scripts\start-frontend.ps1"
