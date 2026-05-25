Set-Location "$PSScriptRoot\..\backend"
$env:FLASK_APP = "run.py"
Write-Host "Starting AIventory backend on http://localhost:5000"
flask run --host 0.0.0.0 --port 5000
