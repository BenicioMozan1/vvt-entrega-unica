# Prepara tudo uma vez (Windows/PowerShell): cópia do MyoHub no commit testado, ambiente Python,
# Chromium e app web.
# Uso: .\scripts\preparar.ps1 [-Origem <url ou caminho de um clone local>]
param([string]$Origem = "https://github.com/DaviAssuncaoPinheiro/tcc.git")
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$Commit = "715b54edb0f1aa98ef2821a1fac26e172f73176a"

if (-not (Test-Path "myohub\.git")) {
    # Um clone novo, só para os testes: o repositório de origem não é alterado.
    git clone --no-checkout $Origem myohub
    if ($LASTEXITCODE -ne 0) { throw "git clone falhou" }
}
git -C myohub checkout --quiet --detach $Commit
if ($LASTEXITCODE -ne 0) { throw "commit $Commit não encontrado na origem" }

if (Get-Command py -ErrorAction SilentlyContinue) { py -3.12 -m venv .venv } else { python -m venv .venv }
if (-not (Test-Path ".venv\Scripts\python.exe")) { throw "Não foi possível criar o .venv: instale o Python 3.12" }
& .\.venv\Scripts\python.exe -m pip install --quiet --upgrade pip
& .\.venv\Scripts\python.exe -m pip install --quiet -r requirements.txt -e .\myohub
& .\.venv\Scripts\python.exe -m playwright install chromium

Push-Location myohub\mobile
npm ci --no-audit --no-fund
Pop-Location
Write-Host "Pronto. Agora: .\scripts\subir_myohub.ps1"
