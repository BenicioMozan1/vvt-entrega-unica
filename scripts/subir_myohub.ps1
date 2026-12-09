# Sobe a API (modo de demonstração, em memória) e o app web do MyoHub em duas janelas, e espera os
# dois responderem. Para parar, feche as duas janelas.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$Raiz = (Get-Location).Path

$env:MODO_DEMO = "1"
$env:CORS_ORIGINS = "http://localhost:8081"
$env:PYTHONPATH = "$Raiz\myohub;$Raiz\myohub\src"
Start-Process -FilePath "$Raiz\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "uvicorn", "treino.api.app:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $Raiz

$env:EXPO_PUBLIC_API_URL = "http://127.0.0.1:8000"
$env:CI = "1"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k", "npx expo start --web --port 8081" `
    -WorkingDirectory "$Raiz\myohub\mobile"

function Esperar($url) {
    for ($i = 0; $i -lt 180; $i++) {
        try { Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 3 | Out-Null; return } catch { Start-Sleep 1 }
    }
    throw "Não respondeu: $url"
}
Esperar "http://127.0.0.1:8000/docs"
Esperar "http://localhost:8081"
try {
    $html = (Invoke-WebRequest -UseBasicParsing -Uri "http://localhost:8081").Content
    if ($html -match 'src="(/index[^"]*)"') {
        Invoke-WebRequest -UseBasicParsing -TimeoutSec 300 -Uri ("http://localhost:8081" + ($Matches[1] -replace "&amp;", "&")) | Out-Null
    }
} catch {}
Write-Host "MyoHub no ar: API http://127.0.0.1:8000 · app web http://localhost:8081"
